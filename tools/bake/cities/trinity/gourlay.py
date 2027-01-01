"""Gourlay, the "Woodheap" (Peter Elliott Architecture + Urban Design, 2006-07), Trinity College, and the small workshop across the drive from it.

Twenty-two students' rooms, a tutor's flat and two flats for visiting scholars, filling the corner between the blank ends of Clarke's and Behan, where the
college once stacked its firewood. Three floors over a half-sunk basement, and a fourth set back behind a terrace. The long fronts are bands: on the north
pale stone, brick and windows under deep concrete hoods; on the south brown render, the same brick and windows under flush lintels. The west end is two
blocks with a slot between them, and stands on four columns over the way through to the car park. The north block has one balcony, a concrete box open to
the north; the south front has another, for a flat. The roof storey is metal and glass on the north, under a white blade that turns the west corner.

Sources, and what each gave
  John Gollings's photographs of August 2007, on the architect's page (peterelliott.com.au/projects/trinity-college-gourlay-wing): 070820_2878, the north
    front and west end from Gate A; 070820_2864, the south front, undercroft and outside steps; five interiors, for the stair and the flats' high lights.
  "Trinity Today" 67 (May 2008), the college's magazine: its cover, the west end nearly square on, also Gollings; page 5, the rooms, flats, cost and
    opening. Numbers 65 and 66 for dates.
  The college's aerial photograph from the north (about-campus.png, 2020 or later): the roof, the roof storey's north front, the stair tower by Clarke's.
  City of Melbourne 3D Point Cloud 2018 and 2023 building footprints (structures 815064, its north-west corner, and 815056), CC BY 4.0: wall planes,
    parapets, roofs, ground.
  The college's campus map of 2022: it numbers the small building 15, "Property & Facilities Services workshop", inside the college's boundary. It is not in
    the photographs of 2007, which show cars parked there, and it is in the point cloud of 2018.

How it was measured: each of the four photographs' cameras was solved from corners the survey gives (within about 5 pixels in 3,200 for most), and the faces
were then flattened to a metric picture and read. Repeated storeys and bays agree to 0.05 m on the long fronts.

  Levels, m AHD      basement lights 42.3-42.7 | brick base to 43.25 | windows 44.06-45.62, 47.06-48.60, 50.05-51.57, and 53.08-54.68 on the south
                     undercroft's soffit 45.68 | north parapet 53.0, south-west 53.1, south 55.66 | flat roof 55.45, stair tower 56.47
  North (photo 2878) five bays 4.55 m apart, windows 3.1 m, from b -29.7: all five on the two upper floors, four on the ground; hoods 0.45 m deep; four
                     basement lights of 1.9 to 3.1 m; downpipes at b -16.8 and -25.9, 0.35 m off the wall. Above (aerial): five doors or door sets, two high windows, 26 lights
  South (photo 2864) windows from b -29.7 (the upper two floors), -22.3, -17.7 and -13.1, a narrow one at -24.9 on three; the stair's window and door b -25.8 to
                     -23.2; three basement lights; balcony b -22.95 to -18.4, 1.3 m deep; downpipes at b -25.8, -18.3, -9.5 with their rain heads
  West (cover)       north block a 76.35 to 81.8, with its balcony at a 78.2 to 79.9 on the second floor; slot 1.25 m; south block a 69.55 to 75.1, two slits;
                     four columns at a 69.8, 73.2, 74.9, 76.7; the undercroft's long window in eight unequal lights, and its bench
  East               mostly hidden by Behan and Clarke's: the tower's plan is the footprints', its top the cloud's
Each window has four lights, one of them narrow, second or third from the left: which, window by window, is as the photographs show.

Estimated: the east wall and the stair tower's lower walls, which no photograph shows, drawn blank; the east end of the south balcony, taken to be glass like
its west; the depth of the slot; the plant behind the screens. Of the workshop only the walls' plan, the roof and their pale colour are
measured: its roller door and door are a guess. Which windows are lit at night is a guess, though the building is as glazed and as bright as the photographs, taken at dusk.
Colours are read from photographs taken at dusk and checked against the aerial, in sun. Left out: brick courses, the stone's joints, stains, the
terraces' furniture and plants, signs, kerbs and the gate.
"""
from shapely.geometry import Polygon, box as rect
from cities.painted import DARK, LIT, CLEAR
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 56.5, (-32.2, -3.8, 67.9, 95.5), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

N, S, W0, W1, E = 81.8, 69.55, -31.35, -30.6, -6.5                # the wall planes: north, south, the two west ends (the north block's, the south block's), east
NS, SS = 76.35, 75.1                                              # the slot between the two west ends, from a 75.1 to 76.35
U0 = -26.05                                                       # the undercroft's east wall
OFF, BRICK, ROOF = 45.68, 43.25, 55.45                            # the undercroft's soffit; the top of the brick base; the flat roof
SILL, HEAD = (44.06, 47.06, 50.05, 53.08), (45.62, 48.6, 51.57, 54.68)
WIDE, NARROW = (.73, .82, .43, .73), (.73, .43, .82, .73)         # a window's four lights from left to right, with the narrow one third, or second


def gourlay():
    k = Kit(); F = k.F; c = k.c
    stone, render, conc = c('#cbbfa3'), c('#b2925f'), c('#b3b2a9')
    brick, frame, zinc, sheet, white = c('#62535a'), c('#303236'), c('#8a9299'), c('#c3c8c9'), c('#dfe1de')
    pipe, screen, slot, timber, silver, glass = c('#55575b'), c('#4d555e'), c('#8a949c'), c('#b4603a'), c('#b9bbb6'), k.p('#b9cdd0', CLEAR)
    low = .18                                                     # how far the brick lies behind the stone and render

    # ---- the core, in brick: it shows only where the skins leave it open
    F.extrude(brick, rect(U0 + low, S + low, -7.35, N - low).union(rect(-7.4, S + low, E - .05, 79.3)), 41, OFF + .1)
    mid = rect(W0 + .45, NS + .2, -7.35, N - low).union(rect(W1 + .22, S + low, E - .05, SS - .2)).union(rect(-28.9, SS - .3, E - .05, NS + .3)).difference(rect(-7.3, 79.3, -5, 90))
    F.extrude(brick, mid, OFF + .08, 52.2)
    F.extrude(brick, rect(-28.5, 73.9, -7.35, 79.1).union(rect(U0 + .15, S + low, E - .05, 74.0)), 52.1, 55.3)

    def window(X, w0, w1, lights, m=frame):
        """A window on X from u = 0 to the right: its glass, and a frame with a bar between each two lights."""
        u1 = sum(lights) + .09 * (len(lights) - 1) + .12; X.box(k.gl, .03, u1 - .03, w0 + .03, w1 - .03, -low - .06, -.1)
        X.relief(m, rect(0, w0, u1, w1).difference(rect(.06, w0 + .06, u1 - .06, w1 - .06)), -.02, -low - .04); u = .06
        for q in lights[:-1]: u += q; X.box(m, u, u + .09, w0 + .03, w1 - .03, -low - .04, -.02); u += .09
    def strip(X, n, w0=42.36, w1=42.72): X.relief(frame, rect(0, w0, n, w1).difference(rect(.07, w0 + .07, n - .07, w1 - .07)), 0, -low - .04); X.box(k.gl, .04, n - .04, w0 + .04, w1 - .04, -low - .06, -.1)
    def downpipe(X, z0, z1, head=(.17, .24)):
        h, t = head; X.box(pipe, -.05, .05, z0, z1, .03, .13); X.box(pipe, -h, h, z1, z1 + t, .0, .24 if h < .3 else .32)

    # ---- the north front: stone, three brick bands of five windows under concrete hoods, the base with its basement lights
    X = F.wall(0, N, 'N'); e, w = 7.3, -W0
    bands = [(8.36, 24.98, SILL[0], 45.72)] + [(8.36, 29.72, SILL[i], HEAD[i] + .07) for i in (1, 2)]
    face = Polygon([(e, BRICK), (-U0, BRICK), (-U0, OFF), (w, OFF), (w, 53.0), (e, 53.0)])
    for u0, u1, w0, w1 in bands: face = face.difference(rect(u0, w0, u1, w1)); X.box(conc, u0 - .03, u1, w1 - .01, w1 + .13, -.1, .45)
    X.relief(stone, face, 0, -low - .1)
    base = rect(e, 41, -U0, BRICK); small = [(21.73, 3.14), (17.07, 3.0), (13.0, 2.53), (9.47, 1.86)]
    for u, n in small: base = base.difference(rect(u, 42.36, u + n, 42.72)); strip(k.at(X, u), n)
    X.relief(brick, base, -.03, -low - .1)
    for i, row in enumerate(((None, WIDE, WIDE, NARROW, WIDE), (NARROW, WIDE, NARROW, WIDE, NARROW), (WIDE, NARROW, WIDE, WIDE, NARROW))):
        for j, q in enumerate(row):
            if q: window(k.at(X, 26.6 - 4.55 * j), SILL[i], HEAD[i], q)
    for u in (16.82, 25.87): X.box(pipe, u - .05, u + .05, 41.5, 51.66, .31, .41); X.box(silver, u - .5, u + .5, 51.81, 51.87, .33, .41)

    X = F.wall(-7.3, 0, 'E'); X.box(stone, 79.4, N - .28, BRICK, 53.0, -.25, 0); X.relief(stone, Polygon([(79.82, 52.6), (81.3, 52.6), (81.3, 53.02), (80.65, 53.1), (80.35, 53.5), (79.82, 53.5)]), -.02, -.48)

    # ---- the south front: render, brick bands under concrete lintels, the roof storey, the balcony, the stair window and its steps
    X = F.wall(0, S, 'S'); R = -9.73
    face = Polygon([(U0, BRICK), (E, BRICK), (E, 55.66), (-26.1, 55.66), (-26.1, 53.1), (W1 + .14, 53.1), (W1 + .14, OFF), (U0, OFF)])
    for u0, w0, w1 in ((-22.35, SILL[0], 45.7), (-29.69, SILL[1], 48.68), (-29.69, SILL[2], 51.68), (-24.95, SILL[3], 54.77)):
        face = face.difference(rect(u0, w0, R, w1)); X.box(conc, W1 + .1 if w1 < 46 else u0, R, w1 - .01, w1 + .21, -.1, .07)
    face = face.difference(rect(-22.35, 52.23, -19.17, 53.1)); face = face.difference(rect(-27, BRICK - 1, -23.2, 45.69)); dark = rect(R, 41, E, 60)               # the render was cast in panels, and some are darker
    for u0, u1, w in ((-25.3, -24.05, 49.4), (-22.6, -21.4, 49.4), (-16.6, R, 49.4), (-23.2, -21.2, 46.5), (-14.7, R, 46.5)): dark = dark.union(rect(u0, w - .85, u1, w + .9))
    X.relief(render, face.difference(dark), 0, -low - .1); X.relief(c('#aa8b59'), face.intersection(dark), 0, -low - .1)
    base = rect(U0, 41, E, BRICK); small = [(-19.56, 2.4), (-15.56, 2.5), (-11.4, 1.9)]
    for u, n in small: base = base.difference(rect(u, 42.25, u + n, 42.6)); strip(k.at(X, u), n, 42.25, 42.6)
    X.relief(brick, base, -.03, -low - .1)
    for i, row in enumerate(((None, WIDE, WIDE, NARROW), (NARROW, WIDE, NARROW, WIDE), (WIDE, NARROW, WIDE, NARROW), (None, None, NARROW, WIDE))):
        for u, q in zip((-29.68, -22.33, -17.72, -13.1), row):
            if q: window(k.at(X, u), SILL[i], HEAD[i], q)
        if i: window(k.at(X, -24.94), SILL[i], HEAD[i], (.76,))
    window(k.at(X, -22.33), 52.25, HEAD[3], (1.4, 1.4)); # the flat's sliding doors on to the balcony
    X.box(conc, -22.95, -18.36, 52.02, 52.18, -.1, 1.33); X.box(conc, -22.95, -18.36, 52.18, 53.34, 1.15, 1.33)
    for u in (-22.92, -18.43): X.box(glass, u, u + .03, 52.25, 53.24, .12, 1.12); X.box(silver, u - .01, u + .04, 53.24, 53.29, .02, 1.16); X.box(silver, u - .01, u + .04, 52.16, 53.26, .5, .55)
    downpipe(X.moved(-25.8), 41.5, 52.0, (.41, .27)); downpipe(X.moved(-18.27), 41.5, 55.05); downpipe(X.moved(-9.5), 41.5, 55.05)
    X.box(k.gl, -25.76, -23.22, BRICK + .03, 45.66, -low - .06, -.1); X.box(k.c('#8ea0a6'), U0, -25.79, BRICK, 45.69, -low - .1, .0)                                          # the stair's window and the door out
    X.relief(silver, rect(-25.77, BRICK, -23.21, 45.68).difference(rect(-25.69, BRICK + .08, -23.29, 45.6)), .0, -low - .05)
    for u in (-24.84, -24.02): X.box(silver, u - .04, u + .04, BRICK + .02, 45.66, -low, -.01)
    X.box(silver, -25.74, -23.25, 45.16, 45.24, -low, -.02); X.relief(frame, rect(-23.99, BRICK + .04, -23.26, 45.17).difference(rect(-23.89, BRICK + .14, -23.36, 45.07)), -.03, -low - .02)
    X.box(conc, -25.28, -23.0, 42.87, 43.06, -.1, 1.3)                                                                    # the landing, eight steps, and the concrete wall before them
    X.relief(conc, Polygon([(-24.6, 42.83), (-23.15, 42.83), (-21.62, 41.8), (-21.62, 41.3), (-20.9, 41.3), (-20.9, 42.8), (-23.0, 44.12), (-24.6, 44.07)]), 1.33, 1.16)
    X.relief(conc, Polygon([(-23.05, 43.06)] + [q for i in range(8) for q in ((-23.05 + .27 * i, 43.06 - .164 * (i + 1)), (-23.05 + .27 * (i + 1), 43.06 - .164 * (i + 1)))] + [(-20.89, 41.3), (-21.62, 41.3), (-21.62, 41.8), (-23.05, 42.77)]), 1.2, .1)
    X.box(silver, -25.26, -24.55, 43.95, 44.0, 1.22, 1.27); X.box(silver, -25.26, -25.21, 43.95, 44.0, .02, 1.25); [X.box(silver, -25.25, -25.22, 43.0, 43.97, d, d + .03) for d in (.1, .65, 1.23)]

    # ---- the two west ends, the slot between them, and the north block's boxed balcony
    X = F.wall(W0, 0, 'W'); X.relief(stone, rect(-N + .28, OFF, -NS, 53.0).difference(rect(-79.87, 49.03, -78.36, 51.67)), 0, -.3)
    X.box(k.gl, -79.84, -78.38, 49.05, 51.65, -.3, -.2); X.box(silver, -79.16, -79.08, 49.03, 51.67, -.26, -.1); X.relief(frame, rect(-79.08, 49.03, -78.37, 51.67).difference(rect(-78.97, 49.14, -78.48, 51.56)), -.1, -.26)
    X.box(conc, -79.87, -78.2, 48.87, 49.03, -.1, .78); X.box(conc, -79.87, -78.2, 51.67, 51.83, -.1, .78); X.box(conc, -78.36, -78.2, 49.0, 51.7, -.1, .78)
    X.box(glass, -79.78, -78.4, 49.1, 50.15, .7, .73); X.box(glass, -79.83, -79.8, 49.1, 50.1, .02, .68); X.box(silver, -79.85, -79.79, 50.1, 50.15, .0, .7)
    X = F.wall(W1, 0, 'W'); face = rect(-SS, OFF, -S, 53.1)
    for i in (1, 2): face = face.difference(rect(-73.15, SILL[i], -72.85, HEAD[i] - .05)); X.box(k.gl, -73.2, -72.8, SILL[i] - .03, HEAD[i], -.2, -.1)
    X.relief(stone, face, 0, -.14); X = F.wall(0, NS, 'S'); X.box(stone, W0 + .3, -28.6, OFF, 53.0, -.25, 0)
    X = F.wall(0, SS, 'N'); X.box(stone, 28.6, -W1 - .14, OFF, 53.1, -.25, 0); F.block(stone, (W1 + .1, W1 + .3, S + .2, SS - .2), 52.1, 53.1); X = F.wall(-29.1, 0, 'W'); X.box(stone, -NS, -SS, OFF, 52.25, -.25, 0); X.box(glass, -NS + .05, -SS - .05, 52.3, 53.3, -.1, -.07)
    F.block(c('#d8d3c4'), (W0 + .16, U0 + .1, NS + .1, N - .16), OFF - .03, OFF + .1); F.block(c('#d8d3c4'), (W1 + .16, U0 + .1, S + .2, SS - .1), OFF - .03, OFF + .1); F.block(c('#d8d3c4'), (-29.1, U0 + .1, SS - .2, NS + .2), OFF - .03, OFF + .1)
    for a in (69.68, 73.0, 74.7, 76.5): F.block(conc, (-30.52, -30.22, a, a + .3), 41, OFF)
    F.block(conc, (-30.57, -30.17, 72.95, 75.05), 41, 42.05); lamp = k.p('#ffe2ae', LIT)
    for b, a in ((-28.6, 72.2), (-28.6, 79.2)): F.plan(lamp, [(b - .13, a - .13), (b + .13, a - .13), (b + .13, a + .13), (b - .13, a + .13)], OFF - .09, OFF)
    X = F.wall(U0, 0, 'W'); X.relief(stone, rect(-N + .28, BRICK, -S - .28, OFF).difference(rect(-76.65, BRICK - 1, -69, OFF - .1)), 0, -low - .1)                            # the undercroft's wall: the stair's long window, and a bench
    X.box(brick, -N + .28, -S - .28, 41, BRICK, -low - .1, -.03); X.box(silver, -76.65, -70.02, BRICK - .02, BRICK + .06, -low, .06); X.box(k.gl, -76.62, -70.04, BRICK + .05, OFF - .08, -low - .1, -.08)
    X.box(k.c('#8ea0a6'), -70.04, -S - .2, BRICK, OFF - .1, -low - .1, .0); k.row(X, [-76.6, -75.5, -74.25, -73.45, -72.6, -71.7, -70.9, -70.08], lambda Y: Y.box(silver, -.04, .04, BRICK + .05, OFF - .08, -low, .05))
    X.relief(k.dark, Polygon([(-75.3, 43.4), (-74.7, 43.4), (-71.0, 45.52), (-71.6, 45.52)]), -.03, -.12)                     # the stair's flight, seen through the glass
    X.box(timber, -81.2, -70.15, 42.1, 42.22, -.05, .36)

    # ---- the roof storey's north front: metal panels and glazed doors, a white blade over them that turns the west corner, and lights above it
    X = F.wall(0, 79.8, 'N'); X.box(zinc, 7.85, 28.8, 52.15, 54.7, -.6, 0); X.box(k.dark, 7.35, 7.9, 52.15, 55.4, -.8, -.3); Y = X.moved(18.0, turn=90); Y.relief(zinc, Polygon([(-.9, 54.6), (.12, 54.6), (-.52, 55.4), (-.9, 55.4)]), 10.75, -10.15); Y.relief(k.gl, Polygon([(.08, 54.7), (.22, 54.7), (-.38, 55.42), (-.52, 55.42)]), 10.25, -10.25); X.box(white, 7.35, 29.58, 54.58, 54.72, -.1, .55); X.box(sheet, 7.35, 28.85, 55.38, 55.5, -.8, -.36)
    k.row(X, [7.95 + .82 * i for i in range(26)], lambda Y: Y.moved(turn=90).relief(silver, Polygon([(.1, 54.7), (.28, 54.7), (-.34, 55.44), (-.5, 55.44)]), .025, -.025))
    for u in (7.95, 9.65, 11.4, 13.2, 16.6, 18.0, 20.1, 21.6, 24.4, 28.5): X.box(silver, u - .06, u + .06, 52.2, 54.6, -.05, .08)
    for u0, u1, w0, bars in ((9.8, 10.6, 52.25, (54.05,)), (13.45, 15.0, 52.25, ()), (15.1, 15.9, 52.25, (53.0, 53.75)), (18.05, 19.3, 52.25, ()), (20.3, 20.95, 54.02, ()), (22.6, 23.35, 54.02, ()), (25.35, 26.95, 52.25, ()), (27.0, 27.75, 52.25, (53.0, 53.75))):
        X.box(k.gl, u0 + .03, u1 - .03, w0 + .03, 54.5, -.1, .05); X.relief(frame, rect(u0, w0, u1, 54.53).difference(rect(u0 + .07, w0 + .07, u1 - .07, 54.46)), .1, -.1); [X.box(frame, u0 + .04, u1 - .04, z, z + .07, -.1, .1) for z in bars]
        if u1 - u0 > 1: m = (u0 + u1) / 2; X.box(frame, m - .05, m + .05, w0 + .04, 54.5, -.1, .1)
    F.block(zinc, (-28.82, -28.5, 74.0, 79.4), 52.15, 55.6); F.block(sheet, (-28.86, -28.42, 73.8, 79.42), 55.56, 55.64); F.block(white, (-29.58, -29.43, 75.0, 80.3), 54.58, 54.72); [F.block(white, (-29.5, -28.6, a, a + .08), 54.6, 54.7) for a in (75.0, 78.74)]
    F.block(zinc, (-28.82, -28.5, 79.35, 79.79), 52.15, 54.75)
    for a0, a1 in ((75.1, 78.72), (78.84, 80.2)): F.block(glass, (-29.45, -28.8, a0, a1), 54.62, 54.65)                        # glass fills the blade's return, and a framed pane stands under it
    X.box(glass, 28.84, 29.5, 52.45, 53.4, -.06, -.03); X.relief(silver, rect(28.8, 52.3, 29.54, 53.48).difference(rect(28.87, 52.45, 29.47, 53.41)), .0, -.09)
    k.turned(silver, -29.2, 70.3, [(.13, 52.4), (.13, 53.75), (.19, 53.78), (.19, 53.98), (.05, 54.05)], 8)
    F.block(zinc, (-28.82, U0 - .1, 73.85, 74.02), 52.15, 55.5); X = F.wall(-26.1, 0, 'W'); X.box(render, -73.9, -S - .28, 52.4, 55.66, -.3, 0)

    # ---- roofs: the terraces, the flat roof behind its parapet, the raised light with the solar panels, screens, plant, and the stair tower by Clarke's
    deck = c('#8f8d86'); F.block(deck, (W0 + .25, -7.4, 79.75, N - .2), 52.1, 52.28); F.block(deck, (W0 + .25, -28.7, NS + .2, 79.8), 52.1, 52.28); F.block(deck, (W1 + .25, -26.15, S + .25, SS - .2), 52.1, 52.48); F.block(stone, (-7.55, -7.3, 79.5, N - .28), 52.1, 53.0)
    for q in ((W1 + .12, -26.5, S + .12, S + .18), (W1 + .12, W1 + .18, S + .12, SS - .12), (W1 + .12, -28.7, SS - .18, SS - .12)): F.block(screen, q, 53.0, 53.85)
    for X, n in ((F.wall(W1 + .22, S + .12, 'S'), 12), (F.wall(W1 + .12, SS - .2, 'W'), 16)):                                # its pattern of slots, in staggered rows
        for j in range(6): k.row(X, [.15 + .3 * i + .15 * (j % 2) for i in range(n)], lambda Y: Y.box(slot, -.1, .1, 53.2 + .105 * j, 53.245 + .105 * j, -.02, .04))
    for q in ((W1 - .0, -26.12, S, S + .3), (W1, W1 + .3, S + .3, SS), (W1 + .3, -28.7, SS - .3, SS)): F.block(conc, q, 53.08, 53.16)
    F.block(sheet, (-28.45, -7.3, 74.0, 79.1), 55.2, ROOF); F.block(sheet, (-25.95, E - .25, S + .25, 74.05), 55.2, 55.38)
    for q in ((-26.13, E + .03, S - .03, S + .32), (-26.13, -25.75, S + .32, 74.0), (E - .32, E + .03, S + .32, 74.7)): F.block(sheet, q, 55.62, 55.7)
    F.block(render, (-26.0, -25.8, S + .3, 73.95), 55.2, 55.64); F.block(render, (E - .3, E, S + .28, 79.45), BRICK, 55.64); F.wall(0, S + .28, 'N').box(zinc, -E + .35, 25.75, 55.2, 55.6, -.1, .06)
    X = F.wall(-13.5, 0, 'E'); X.relief(sheet, Polygon([(75.0, 55.3), (75.0, 55.5), (72.35, 56.25), (72.2, 56.25), (72.2, 56.15), (72.4, 56.1), (72.4, 55.3)]), 0, -9.8); F.wall(0, 72.4, 'S').box(k.gl, -23.2, -13.6, 55.6, 56.05, -.1, .08)
    k.row(F.wall(0, 72.4, 'S'), [-23.2 + 1.2 * i for i in range(9)], lambda Y: Y.box(silver, -.03, .03, 55.58, 56.07, .0, .11))
    k.row(F.wall(0, 75.0, 'N'), [14.54 + 1.04 * i for i in range(8)], lambda Y: Y.moved(turn=90).relief(c('#4c525c'), Polygon([(-2.4, 56.25), (-.12, 55.6), (-.12, 55.66), (-2.4, 56.31)]), .5, -.5))
    for q in ((-26.7, -22.0, 75.62, 75.7), (-22.08, -22.0, 75.05, 75.62), (-11.3, -8.1, 72.7, 72.78), (-11.3, -11.22, 71.4, 72.7)): F.block(zinc, q, 55.3, 56.35)
    for b, a, h in ((-8.0, 73.2, .6), (-8.3, 70.9, .55), (-22.3, 78.1, .5)): F.block(white, (b - .45, b + .45, a - .2, a + .2), 55.3, ROOF + h)
    F.block(white, (-22.4, -21.5, 75.2, 75.6), 55.95, 56.45); F.block(sheet, (-7.35, E - .28, 74.0, 76.95), 55.2, 55.42); F.block(zinc, (-21.6, -8.7, 75.05, 75.85), 55.3, ROOF + .07)
    for b, a in ((-27.5, 78.3), (-17.2, 78.2), (-16.9, 76.4), (-11.4, 76.7), (-9.6, 77.4)): F.block(white, (b - .07, b + .07, a - .07, a + .07), 55.3, ROOF + .32)
    F.block(k.dark, (-8.55, -7.6, 77.0, 79.3), 55.3, ROOF + .06); [F.block(silver, (b, b + .05, 78.2, 78.25), 55.4, 56.4) for b in (-8.4, -7.95)]
    F.extrude(stone, rect(-7.3, 76.9, -4.7, 79.5).union(rect(-6.6, 74.7, -3.9, 76.9)), 41, 55.84); F.extrude(stone, rect(-7.3, 76.9, -4.7, 79.5).difference(rect(-7.16, 77.04, -4.84, 79.36)), 55.8, 56.42); F.block(sheet, (-7.1, -4.9, 77.1, 79.3), 55.8, 56.15)
    F.extrude(sheet, rect(-7.33, 76.87, -4.67, 79.53).difference(rect(-7.13, 77.07, -4.87, 79.33)), 56.4, 56.47); F.block(sheet, (-6.55, -3.87, 74.67, 76.88), 55.82, 55.9)

    # ---- the Property & Facilities Services workshop, across Gate A's drive
    shed, door = c('#b4b8b2'), c('#8d928f'); q = (-30.0, -18.15, 89.2, 95.05); F.block(shed, q, 41, 45.1); k.gabled(sheet, q, 45.17, 45.3, 'b', .08); X = F.wall(0, 89.2, 'S'); X.box(door, -28.6, -25.2, 41, 44.5, -.1, .05); X.box(door, -21.2, -20.2, 41, 44.2, -.1, .05)
    [X.box(silver, -28.6, -25.2, 42.3 + .55 * i, 42.34 + .55 * i, 0, .09) for i in range(4)]; X.box(sheet, -30.05, -18.1, 45.0, 45.15, -.05, .15); F.wall(0, 95.05, 'N').box(sheet, 18.1, 30.05, 45.0, 45.15, -.05, .15)
    return k.out('Gourlay')
