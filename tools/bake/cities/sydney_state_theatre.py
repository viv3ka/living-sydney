"""The State Theatre, 49 Market Street, Sydney (Henry E. White, with John Eberson's ideas; opened 7 June 1929), with the State
Shopping Block over its foyers: the Commercial Gothic front on Market Street, its awning, the vertical STATE sign, the
entrance beneath, and behind them the auditorium and stage under one roof filling the lot to Parlour Lane. Painted pieces, one for
each colour and light (cities/painted.py), coloured from cities/heritage.py where it has the colour.

Sources:
  OpenStreetMap        way 387743064 "State Theatre Building" (49 Market Street, 12 levels) is the office block on Market
                       Street: 27.8 m of frontage, 15 m deep at full width, then 22.7 m wide back to 42.5 m from the street.
                       Way 588853877 (tagged 478 George Street) is the theatre behind it: with the block it makes 2,500 m2,
                       the 2,516 m2 Wikipedia gives for the site, and its outline matches the auditorium's roof in NSW's
                       orthophoto, including the diagonal north-west edge and the narrow arm out to George Street (the exit
                       passage the theatre's specifications call the "Showcase - George Street"). Gowings (way 387743065)
                       abuts the block on the west; Parlour Lane runs down the east side (the 4.6 m gap OSM leaves).
  Wikipedia            "State Theatre (Sydney)": 56.8 m high; eleven storeys of the State Shopping Block over the theatre;
                       Gothic street fronts; 2,034 seats in stalls, mezzanine and dress circle, under a domed ceiling.
  State Theatre        "Technical Specifications" (October 2019): the stage plan, drawn to scale (proscenium 11,250 mm), puts
                       the stage in a corner of the site, its two back walls square to each other and the proscenium across
                       the corner at 24 and 66 degrees to them; grid 17.0 m above the stage, stage 1.1 m above the stalls
                       floor, setting line 11.6 m from the back wall; the Market Street awning 27,000 x 1,100 mm (its fascia
                       banner) and the marquee banner 3,150 x 915 mm; equipment is lowered from street level to the stage.
  NSW 5 m elevation    bare earth: Market Street 19.0 m AHD at the west end of the front, 18.65 m at the east; Parlour Lane
                       rises to 19.9 m; George Street 20.3 to 20.9 m.
  NSW orthophoto       (maps.six.nsw.gov.au NSW_Imagery, read at 15 px/m with the afternoon sun in the west) the roofs. The
                       auditorium and stage share one big light-grey metal roof: a sunlit west slope, a flat-looking middle
                       band between two straight creases 12.3 m apart, and a darker, narrower east slope to an eave line
                       short of the lane; creases and eave run at 333 degrees, parallel to the stage plan's axis. No fly
                       tower stands above it (none casts a shadow, and a seam across the roof where the proscenium wall
                       should be is the only sign of the stage). Lower flat roofs: a strip by the lane north-east of the
                       eave (a fan housing on it), a 4 m strip along the back of the lot, and the George Street arm with
                       its plant. Four round ventilators on the big roof. Where it meets the arm stands an open steel frame
                       about 6 x 5 m, braced, with a stay down to the back strip: it is real (it casts a shadow some 3 m
                       long, against 2 m for the ventilators), though what it carried is not recorded here (perhaps the
                       roof sign of 1929, whose application the City of Sydney Archives holds). The office block's plant:
                       a long plant room, a round cooling tower, rows of fans. The heritage listing and the conservation
                       plans (Graham Brooks 2000 and 2011, "State Theatre, stage & annex") would settle the heights, but
                       the plans are under copyright and not online, and the listing's page did not load.
  Photographs          Wikimedia Commons, category "State Theatre, Sydney": "(1)State Theatre 062" (the front square on,
                       from below), "(1)State Theatre 063" (the knights and shields of the third floor), "(1)State Theatre
                       Sydney-1a" (the east end and the sign at night), "State Theatre, Sydney" and "Sydney NSW 2000,
                       Australia - panoramio (325)" (the front obliquely, from each end), "State Theatre and Gowings building
                       on Market Street, Sydney" (the east wall over the lane), "State thearte front2" and "Statetheatre
                       facade" (the entrance under the awning), "State 2" and "State 3" (Flickr, the knights' lanterns, the
                       beasts and the sign's S at close range), "State theater - panoramio" (the awning's chandeliers), the
                       opening night (SLNSW FL988861) and Sam Hood's Gowings and State at night (1932-34).

Which measures are which:
  Published: the overall 56.8 m (taken as the tips of the pinnacles on the crown), the awning's 27 m and its 1.1 m fascia, the
    marquee board, the stage's grid height and the stage plan's dimensions.
  From the footprint (OSM, checked on the orthophoto to about a metre): the lot, the frontage and the block's depth. The
    roof's creases, eave, strips, ventilators, fan and frame are placed from the orthophoto, to about half a metre (more where
    a tall roof leans in the picture: the block's south wall shows as a 6 m band, so its parapet leans about that far).
  From the ground model: the street and lane levels, to a few decimetres.
  Read off photographs: everything else on the front. The storeys were counted (ground floor; the arcade of three arches
    and two narrow end bays, two storeys high; a plain band; then seven storeys to the parapet of the wings and eight to the
    crown), and their heights fitted by a projective map to the window heads of "062" (residual 2 px) with 4.0 m floors,
    which puts the pinnacles at the published 56.8 m; good to about half a metre in height. Bay widths are scaled from the
    frontage on "Sydney-1a", good to about 0.3 m. The awning's height comes from the doors and the marquee beneath it (soffit
    about 5.6 m), each good to about a metre. The vertical sign is read against the knights and the lancet of the end bay on
    "Sydney-1a", "State Theatre, Sydney" and "State 2": its lettered panel from 10.9 to 22.5 m (the S beside the knights'
    lanterns, the E beside the arcade's crowns), five letters 1.8 m high on a 2.3 m pitch, five bars at each end, a scroll
    on top to 25.6 m and a stepped bracket down to 7.4 m; blade 2.1 m deep, 0.6 m thick; good to about a metre. The knights
    stand at the third floor (corbel 14.3, figure 15.5 to 18.4, lantern to 21 m), the crown's belfry openings are 1.9 m
    tall and the star cresting fills 52.0 to 53.4 m, all from "062", to about half a metre.
  Estimated, not measured: the heights behind the front. The big roof's flat band is taken 19.5 m above Market Street
    (enough over a stage below street level for the published 17 m grid), its west slope at 17 degrees and its east slope at
    24 degrees (steeper, as its darker shade says), never lower than 13.5 m; the strip by the lane 12.5 m, the back strip
    11.5 m, the George Street arm 12.1 m, the steel frame 3.2 m tall; the block's rear is taken at the front's height, as the
    orthophoto's single roof suggests. Colours are matched by eye to the photographs; the front's render is a pale warm cream
    (#dcd2b9), a shade lighter and less yellow than heritage.RENDER, as the overcast close-ups ("State 2", "State 3") show it
    near neutral and the sunlit ones a light cream.
Not modelled: the interior; the glazing bars of most windows; the ornament of the gilt faience under the awning, beyond its
frames; the Art Deco shopfront's detail; the stage as a volume of its own (the theatre's stage plan fits the lot's
south-east corner, but no separate stage house shows from above, so it is left under the common roof); the sign's neon
tubes inside each letter (the letters glow white whole).
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiPolygon, box as rect
from shapely import union_all, set_precision
from geo import fwd
from cities.painted import Paint, Wall, ellipse, PAINT, LIT, DARK, GLASS
from cities.sydney_landmarks import Mesh
from cities.heritage import RENDER, IRON, LEAD, WINDOW

# ---- where it stands (lon, lat), from OpenStreetMap
FRONT_E, FRONT_W = (151.2076602, -33.8708206), (151.2073600, -33.8708243)   # the Market Street front's east and west ends
BLOCK = [(151.2073600, -33.8708243), (151.2073860, -33.8708247), (151.2076602, -33.8708206), (151.2076636, -33.8712039),
         (151.2074184, -33.8712082), (151.2074115, -33.8709576), (151.2073599, -33.8709597)]                       # way 387743064
LOT = [(151.2076636, -33.8712039), (151.2074184, -33.8712082), (151.2074250, -33.8712574), (151.2073258, -33.8713554),
       (151.2072963, -33.8714032), (151.2071863, -33.8714099), (151.2071876, -33.8713921), (151.2071043, -33.8713913),
       (151.2071050, -33.8714015), (151.2071092, -33.8715544), (151.2076757, -33.8715381), (151.2076764, -33.8715134),
       (151.2076798, -33.8713865)]                                                                                      # way 588853877
LOT_SE = (151.2076757, -33.8715381)          # the lot's south-east corner: plan positions behind are from here
MARKET = 18.9                                # Market Street at the middle of the front, m AHD (NSW 5 m model)
BASE = -3.2                                  # every wall's foot, below Market Street: 15.7 m AHD, 2.9 m under the lane's lowest

# ---- the front, in metres: u west of the front's middle (to the right of someone in Market Street facing it), w above
# Market Street, d out from the face of the wall. Bays (from "Sydney-1a" and "062"): a narrow bay at each end (3.7 m), three
# arch bays (6.8 m) between them; above the arches, over each end bay two windows, over each side arch three windows between
# two beaded shafts, over the middle arch three more, and big piers carrying knights between the middle and the sides.
HALF = 13.89
PIERS = [(3.4, 0.8, 0.5), (10.2, 0.6, 0.35), (13.67, 0.22, 0.2)]   # pier centres (and their mirror), half widths, projection
WINDOWS = dict(outer=([11.45, 12.85], 0.5), wing=([5.1, 6.9, 8.7], 0.65), centre=([-1.75, 0.0, 1.75], 0.65))
SHAFTS = dict(wing=[6.0, 7.8], centre=[-0.875, 0.875])             # the beaded shafts (wing ones mirrored)
FLOOR, HEAD3, SILL3 = 4.0, 17.3, 15.4                              # floor height; the third floor's window head and sill
ROWS_WING, ROWS_CENTRE = 7, 8                                      # window rows from the third floor up: to the ninth, the tenth
PARAPET, CORNICE = 43.7, 44.0                                      # the wings' parapet and coping
CROWN = dict(panels=(45.8, 48.6), belfry=(49.6, 51.5), crest=(52.0, 53.4), roof=51.75, top=53.6, piers=55.0, tip=56.8)
AWNING = (5.6, 6.7, 3.8)                                           # soffit, top of the fascia, projection
ARCH = dict(sill=7.5, transom=(9.7, 10.5), spring=11.4, crown=13.2, band=(13.9, 15.4))
SIGN = dict(u=-10.2, d=(0.45, 2.55), w=(7.4, 25.6), bands_low=(9.6, 10.9), panel=(10.9, 22.5), bands_high=(22.5, 23.8),
            letter=1.8)                                            # the vertical STATE sign on the pier east of the arches
# ---- behind: plan positions in metres east and north of LOT_SE, read off NSW's orthophoto (about 0.5 m); heights above
# Market Street, estimates (see above)
AXIS = ((-7.51, 4.0), (-0.454, 0.891))       # the auditorium roof's axis, midway between its two creases, and its way to Market St
TOP_HALF, EAST_EAVE = 6.15, 10.95            # the flat top's half width (the creases 12.3 m apart); the east eave from the axis
SOUTH = (4.0, 3.6)                           # the back strip's north edge, north of LOT_SE at its east and at 90 m west
ARM_E = -35.7                                # the George Street arm, west of this
VENTS = [(-17.1, 27.1), (-24.5, 19.4), (-18.8, 7.9), (-6.7, 7.7)]
FAN = (-2.3, 25.1)
FRAME = [(-35.9, 13.7), (-29.9, 15.1), (-26.9, 11.7), (-32.9, 9.0)]   # the steel frame's corners
STAY = ((-33.6, 9.4), (-30.6, 3.7))
AUD_TOP, W_SLOPE, E_SLOPE, AUD_EAVE = 19.5, 0.30, 0.45, 13.5
NE_TOP, SOUTH_TOP, ARM_TOP, FRAME_H, ROOF = 12.5, 11.5, 12.1, 3.2, 43.2

COL = dict(render='#dcd2b9', mould='#e5dcc7', shade='#b9ad95', gold='#c0924e', red='#b3252b', red_dark='#7c2622', soffit='#ebe5d7',
           black='#1d1c1e', chrome='#c9ccce', letter='#fbf4e6', neon='#ff4433', bulb='#ffd58c', brick='#b5a58c', frame='#3b3d40',
           plant='#a9aaa6', deck='#b4b7b6', dark='#2a2420', steel='#6c6f70', glass=WINDOW, iron=IRON, lead=LEAD, lattice='#55585a')
def _arc(cx, cy, rx, ry, a0, a1, n=9):
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]


# slab-serif capitals, as on the sign (Clarendon-like: bracketless slab serifs, a round S), strokes in a unit box
LETTERS = {'S': [_arc(.5, .755, .43, .235, 28, 270) + _arc(.5, .255, .43, .245, 90, -152)[1:], [(.9, .9), (.9, .76)], [(.1, .1), (.1, .25)]],
           'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)], [(.27, 0), (.73, 0)], [(.04, 1), (.04, .8)], [(.96, 1), (.96, .8)]],
           'A': [[(.06, 0), (.5, 1), (.94, 0)], [(.25, .33), (.75, .33)], [(-.06, 0), (.24, 0)], [(.76, 0), (1.06, 0)]],
           'E': [[(.92, 1), (.1, 1), (.1, 0), (.92, 0)], [(.1, .52), (.68, .52)], [(.92, 1), (.92, .8)], [(.92, 0), (.92, .2)], [(.68, .62), (.68, .42)]]}


def front():
    return Wall.between(FRONT_E, FRONT_W, MARKET)


def ud(F, lonlat):
    """(u, d) of a point in the front's frame."""
    x, n = fwd(*lonlat); v = np.array([float(x), float(n), MARKET]) - F.O; return float(v @ F.U), float(v @ F.N)


def plan(F, east, north, at=LOT_SE):
    """(u, d) of the point east and north metres from `at`."""
    x, n = fwd(*at); v = np.array([float(x) + east, float(n) + north, MARKET]) - F.O; return float(v @ F.U), float(v @ F.N)


class Plan:
    """The front's frame with its second and third axes swapped, so that Wall.relief draws a solid on a plan outline in
    (u, d) between heights given as functions of (u, d). Swapping two axes turns the solid inside out: roofed() turns it back."""
    def __init__(s, F): s.F = F
    def P(s, u, d, w): return s.F.P(u, w, d)


def roofed(F, m, poly, top, bottom):
    t = Mesh(); Wall.relief(Plan(F), t, poly, top, bottom)
    if t.n: v, f = t.arrays(); m.add(v, f[:, ::-1])


def tudor(uc, half, w0, spring, crown, n=6):
    """A four-centred (Tudor) arch over an opening from w0: arcs of a third of the span at the springing, flat sides to the point."""
    r = half * 0.62; pts = [(uc - half, w0), (uc + half, w0)]
    th = np.radians(np.linspace(0, 58, n)); side = [(uc + half - r + r * math.cos(t), spring + r * math.sin(t)) for t in th]
    pts += side + [(uc, crown)] + [(2 * uc - a, b) for a, b in side[::-1]]
    return Polygon(pts)


def pointed(uc, half, w0, spring, crown, n=6):
    """A pointed (lancet) arch: equilateral arcs struck from the far springings, stretched to the crown asked for."""
    R = 2 * half; a = np.linspace(0, math.pi / 3, n); xr = uc - half + R * np.cos(a); hr = R * np.sin(a) * (crown - spring) / (R * math.sin(math.pi / 3))
    side = [(x, spring + h) for x, h in zip(xr, hr)][:-1]
    return Polygon([(uc - half, w0), (uc + half, w0)] + side + [(uc, crown)] + [(2 * uc - x, h) for x, h in side[::-1]])


def mirrored(us): return sorted(set([round(x, 4) for x in us] + [round(-x, 4) for x in us]))


def letters(W, m, text, u0, w0, hgt, wid, gap, front, back, vertical=False, stroke=.1):
    """Stroke letters raised on a wall: across from (u0, w0), or stacked downward from the top letter's foot at w0."""
    x, y = u0, w0
    for ch in text:
        if ch != ' ':
            shape = union_all([LineString([(x + a * wid, y + b * hgt) for a, b in st]).buffer(stroke, cap_style='square', join_style='mitre')
                               for st in LETTERS[ch]]).simplify(0.02).buffer(0)
            shape = set_precision(union_all([Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > .05])
                                             for g in getattr(shape, 'geoms', [shape])]), 0.01)
            W.relief(m, shape, front, back)
        if vertical: y -= hgt + gap
        else: x += wid + gap


def state_theatre():
    F = front(); p = Paint(); C = lambda k, light=None: p(COL[k], light)
    octa = lambda r, c=(0, 0), k=8: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(np.arange(k) * 360 / k + 180 / k)]
    sq = lambda hu, hd, c=(0, 0): [(c[0] - hu, c[1] - hd), (c[0] + hu, c[1] - hd), (c[0] + hu, c[1] + hd), (c[0] - hu, c[1] + hd)]
    head = lambda k: HEAD3 + FLOOR * k
    cols = [(u, h, 'outer') for u in mirrored(WINDOWS['outer'][0]) for h in [WINDOWS['outer'][1]]] + \
           [(u, WINDOWS['wing'][1], 'wing') for u in mirrored(WINDOWS['wing'][0])] + [(u, WINDOWS['centre'][1], 'centre') for u in WINDOWS['centre'][0]]

    # ================================================================ the office block behind the front
    blk = Polygon([ud(F, q) for q in BLOCK])
    mass = blk.intersection(rect(-99, -99, 99, -0.7)).buffer(-0.3, join_style=2)
    F.prism(C('render'), mass, BASE, ROOF)
    F.prism(C('lead'), mass.buffer(-0.05, join_style=2), ROOF - 0.2, ROOF + 0.12)                     # the roof, inside the parapets
    # its other walls: rendered like the front, windows on every floor where they look over the lane, the light well and
    # the auditorium; plain where Gowings abuts it
    ring = list(blk.exterior.coords)[:-1]; rows = [8.6, 12.4] + [head(k) for k in range(ROWS_WING)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        a, b = np.array(a), np.array(b); L = float(np.linalg.norm(b - a))
        if L < 1 or max(abs(a[1]), abs(b[1])) < 0.5: continue                              # the front is drawn below
        t = (b - a) / L; n = np.array([t[1], -t[0]])
        if blk.contains(Polygon(sq(.05, .05, tuple((a + b) / 2 + n * .5)))): n = -n         # face out of the block
        S = Wall.__new__(Wall); S.O = F.P((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2); S.N = F.U * n[0] + F.N * n[1]
        S.U = np.array([-S.N[1], S.N[0], 0.])                                                 # U x UP = N, as Wall has it
        party = min(a[0], b[0]) > HALF - 1 and min(a[1], b[1]) > -16                          # Gowings, beside the front's 15 m
        holes = []
        if not party and L > 4:
            k = int((L - 2.5) // 3.3) + 1; us = np.linspace(-(k - 1) * 3.3 / 2, (k - 1) * 3.3 / 2, k)
            south = min(a[1], b[1]) < -40 and abs(a[1] - b[1]) < 3                           # over the auditorium's roof
            holes = [rect(x - .6, wh - 2.0, x + .6, wh) for wh in rows if wh > (21.5 if south else 7.0) for x in us]
        face = rect(-L / 2, BASE, L / 2, CORNICE)
        if holes: face = face.difference(union_all(holes))
        S.relief(C('render'), face, 0.0, -0.35)
        for h_ in holes: x0, y0, x1, y1 = h_.bounds; S.box(C('glass', GLASS), x0, x1, y0, y1, -0.34, -0.18)
        S.box(C('mould'), -L / 2, L / 2, CORNICE - .25, CORNICE + .05, -0.36, 0.12)              # coping
    # plant on the roof, from the orthophoto (metres east and north of the lot's north-east corner, the block's south-east)
    NE = LOT[0]
    for (e0, n0, e1, n1, h) in [(-16.1, 16.0, -9.7, 34.8, 3.4), (-8.7, 11.0, -5.7, 27.0, 1.8), (-4.8, 13.0, -0.9, 19.0, 3.0), (-20.5, 3.0, -15.0, 8.0, 2.2), (-6.0, 30.5, -1.5, 36.0, 2.4)]:
        F.prism(C('plant'), Polygon([plan(F, e, n, NE) for e, n in ((e0, n0), (e1, n0), (e1, n1), (e0, n1))]), ROOF, ROOF + h)
    cu, cd = plan(F, -12.2, 13.6, NE); F.prism(C('plant'), octa(2.8, (cu, cd), 14), ROOF, ROOF + 3.6)
    F.prism(C('lead'), octa(2.5, (cu, cd), 14), ROOF + 3.6, ROOF + 4.0)

    # ================================================================ the front
    holes, glass, deep = [], [], []
    # third to tenth floors: windows in their reveals
    for u, hw, kind in cols:
        rows = ROWS_CENTRE if kind == 'centre' else ROWS_WING
        for k in range(rows):
            h1 = head(k); h0 = SILL3 if k == 0 else h1 - 2.0
            holes.append(rect(u - hw, h0, u + hw, h1))
    # the arcade: three Tudor arches, two storeys high, and a lancet in each end bay
    for uc in (-6.8, 0.0, 6.8):
        holes.append(tudor(uc, 2.5, ARCH['sill'], ARCH['spring'], ARCH['crown']))
    for uc in (-12.05, 12.05):
        holes.append(rect(uc - .65, ARCH['sill'] + .3, uc + .65, ARCH['transom'][0]))
        holes.append(pointed(uc, .65, ARCH['transom'][1], ARCH['spring'] + .3, ARCH['crown'] - .4))
    # the crown: three belfry lights
    bel = [pointed(u, .45, CROWN['belfry'][0], CROWN['belfry'][1] - .9, CROWN['belfry'][1]) for u in WINDOWS['centre'][0]]
    # and the cresting over them: a parapet pierced with six-pointed stars, open to the sky (the crown's roof is below them)
    cw = sum(CROWN['crest']) / 2; ch = (CROWN['crest'][1] - CROWN['crest'][0]) / 2
    stars = [Polygon([(u + (ch if k % 2 == 0 else ch * .5) * math.sin(math.pi * k / 6), cw + (ch if k % 2 == 0 else ch * .5) * math.cos(math.pi * k / 6))
                      for k in range(12)]) for u in WINDOWS['centre'][0]]
    face = union_all([rect(-HALF, 5.4, HALF, PARAPET), rect(-2.65, PARAPET - .1, 2.65, CROWN['top'])]).difference(union_all(holes + bel + stars))
    F.relief(C('render'), face, 0.0, -0.6)
    for h_ in holes: F.relief(C('glass', GLASS), h_, -0.3, -0.45)
    for u, hw, kind in cols:                                                                   # steel frames: a mullion and a transom
        for k in range(ROWS_CENTRE if kind == 'centre' else ROWS_WING):
            h1 = head(k); h0 = SILL3 if k == 0 else h1 - 2.0
            F.box(C('steel'), u - .08, u + .08, h0 - .05, h1 + .05, -0.36, -0.2); F.box(C('steel'), u - hw - .05, u + hw + .05, h1 - .75, h1 - .59, -0.36, -0.2)
    for b_ in bel:
        F.relief(C('glass', GLASS), b_, -0.3, -0.45); x0, y0, x1, y1 = b_.bounds
        F.box(C('steel'), (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y0 - .05, y1 - .3, -0.36, -0.2); F.box(C('steel'), x0 - .05, x1 + .05, y0 + .85, y0 + 1.01, -0.36, -0.2)
    F.box(C('render'), -2.65, 2.65, PARAPET - .2, CROWN['roof'], -5.0, -0.5)                   # the crown's body behind its face
    for a, b, c_, e in ((-2.65, -2.3, -5.0, -0.5), (2.3, 2.65, -5.0, -0.5), (-2.65, 2.65, -5.0, -4.65)):
        F.box(C('render'), a, b, CROWN['roof'] - .1, CROWN['top'], c_, e)                       # its parapets on the other three sides
    F.box(C('lead'), -2.3, 2.3, CROWN['roof'] - .3, CROWN['roof'] + .12, -4.65, -0.55)
    # mullions and transoms of the arcade, and its entablature between the storeys
    for uc in (-6.8, 0.0, 6.8):
        F.box(C('mould'), uc - 2.5, uc + 2.5, ARCH['transom'][0], ARCH['transom'][1], -0.42, -0.05)
        F.box(C('render'), uc - 2.4, uc + 2.4, ARCH['transom'][0] + .25, ARCH['transom'][1] - .25, -0.42, 0.08)
        for du in (-0.85, 0.85):
            F.box(C('frame'), uc + du - .08, uc + du + .08, ARCH['sill'] - .15, ARCH['crown'] - .4, -0.38, -0.22)
        F.box(C('frame'), uc - 2.55, uc + 2.55, ARCH['spring'] + .19, ARCH['spring'] + .35, -0.38, -0.22)
        lab = tudor(uc, 2.85, ARCH['sill'] - .3, ARCH['spring'], ARCH['crown'] + .35).difference(tudor(uc, 2.55, ARCH['sill'] - .5, ARCH['spring'], ARCH['crown'] + .05))
        F.relief(C('mould'), lab, 0.16, -0.1)                                                     # the hood mould round each arch
        F.relief(C('mould'), rect(uc - 2.9, 7.25, uc + 2.9, 13.75).difference(rect(uc - 2.72, 7.25, uc + 2.72, 13.57)), 0.13, -0.1)   # its square frame
        for sgn in (-1, 1):                                                                      # a trefoil in each spandrel
            F.relief(C('mould'), ellipse(uc + sgn * 2.35, 13.05, .24, .24, 8).difference(ellipse(uc + sgn * 2.35, 13.05, .08, .08, 6)), 0.1, -0.1)
    for uc in (-12.05, 12.05):
        lab = pointed(uc, .9, ARCH['transom'][1] - .2, ARCH['spring'] + .3, ARCH['crown'] - .1).difference(pointed(uc, .68, ARCH['transom'][1] - .3, ARCH['spring'] + .3, ARCH['crown'] - .37))
        F.relief(C('mould'), lab, 0.14, -0.1)
        F.box(C('mould'), uc - .75, uc + .75, ARCH['transom'][0] - .1, ARCH['transom'][1] + .1, -0.45, 0.06)
        F.relief(C('mould'), ellipse(uc, ARCH['crown'] - 1.25, .28, .28, 8).difference(ellipse(uc, ARCH['crown'] - 1.25, .12, .12, 8)), -0.15, -0.35)   # tracery
        F.box(C('mould'), uc - .08, uc + .08, ARCH['transom'][1] - .05, ARCH['crown'] - 1.5, -0.38, -0.2)
    # strings and the plain band over the arcade
    F.box(C('mould'), -HALF + .15, HALF - .15, ARCH['band'][0] - .2, ARCH['band'][0], -0.1, 0.18)
    F.box(C('mould'), -HALF + .15, HALF - .15, ARCH['band'][1] - .35, ARCH['band'][1] - .1, -0.1, 0.3)
    F.box(C('mould'), -HALF + .15, HALF - .15, 6.9, 7.15, -0.1, 0.16)                                       # sill course over the awning
    # third floor: deep window heads, and the shield frieze over them
    for u, hw, kind in cols:
        F.box(C('mould'), u - hw - .18, u + hw + .18, HEAD3 - .12, HEAD3 + .4, -0.2, 0.36)
        for s in (-1, 1): F.box(C('render'), u + s * (hw + .1) - .1, u + s * (hw + .1) + .1, SILL3, HEAD3, -0.2, 0.22)
        shield = Polygon([(u - .32, 18.75), (u + .32, 18.75), (u + .32, 18.3), (u, 17.95), (u - .32, 18.3)])
        leaves = union_all([ellipse(u + s * .52, 18.35, .2, .34, 8) for s in (-1, 1)])
        F.relief(C('mould'), union_all([shield, leaves]), 0.14, -0.1)
    F.box(C('mould'), -HALF + .15, HALF - .15, 18.95, 19.15, -0.1, 0.2)                                     # the frieze's top
    # spandrel panels between the middle bay's windows
    for u in WINDOWS['centre'][0]:
        for k in range(1, ROWS_CENTRE):
            w0, w1 = head(k - 1) + .3, head(k) - 2.0 - .3
            if k == 1: w0 = 19.25
            fr = rect(u - .6, w0, u + .6, w1).difference(rect(u - .45, w0 + .15, u + .45, w1 - .15))
            F.relief(C('mould'), fr, 0.12, -0.1)
    # crown: panels, the belfry's frames, cresting
    for u in WINDOWS['centre'][0]:
        fr = rect(u - .62, CROWN['panels'][0], u + .62, CROWN['panels'][1]).difference(rect(u - .46, CROWN['panels'][0] + .16, u + .46, CROWN['panels'][1] - .16))
        F.relief(C('mould'), fr, 0.12, -0.1)
        lab = pointed(u, .62, CROWN['belfry'][0] - .2, CROWN['belfry'][1] - .9, CROWN['belfry'][1] + .2).difference(pointed(u, .47, CROWN['belfry'][0] - .3, CROWN['belfry'][1] - .9, CROWN['belfry'][1] + .02))
        F.relief(C('mould'), lab, 0.14, -0.1)
    F.box(C('mould'), -2.65, 2.65, PARAPET - .3, PARAPET + .05, -0.2, 0.25)
    F.box(C('mould'), -2.65, 2.65, CROWN['belfry'][0] - .45, CROWN['belfry'][0] - .25, -0.2, 0.2)
    F.box(C('mould'), -2.7, 2.7, CROWN['top'] - .3, CROWN['top'] + .12, -0.2, 0.28)
    F.box(C('mould'), -2.65, 2.65, CROWN['crest'][0] - .3, CROWN['crest'][0] - .12, -0.2, 0.16)  # sill under the stars
    # wings' and end bays' cornice
    F.box(C('mould'), -HALF + .15, HALF - .15, PARAPET, CORNICE, -0.3, 0.25)
    F.box(C('mould'), -HALF + .15, HALF - .15, PARAPET - .45, PARAPET - .3, -0.1, 0.12)

    # ---- piers: the big ones carrying knights, the ones at the ends of the arcade, and the corners
    for uc0, hw, pd in PIERS:
        for uc in (-uc0, uc0):
            top = {3.4: CROWN['piers'] - 2.2, 10.2: CORNICE + 1.2, 13.67: CORNICE + .6}[uc0]
            F.box(C('render'), uc - hw, uc + hw, BASE, top, -0.3, pd)
            # set-offs with gablets, the shaft stepping back as it rises
            for z in ({3.4: (PARAPET + .2, 49.0), 10.2: (38.0,), 13.67: ()}[uc0]):
                F.box(C('mould'), uc - hw - .05, uc + hw + .05, z - .25, z, -0.3, pd + .08)
                F.relief(C('mould'), Polygon([(uc - hw, z), (uc + hw, z), (uc, z + hw * 1.1)]), pd + .08, pd - .2)
            if uc0 == 3.4:
                # above the wings the pier rises in two stages to a pinnacle on the crown
                F.box(C('render'), uc - hw + .12, uc + hw - .12, top, CROWN['piers'], -0.3, pd - .12)
                F.box(C('mould'), uc - hw + .02, uc + hw - .02, CROWN['piers'] - .3, CROWN['piers'] + .1, -0.35, pd - .02)
                cpin = (uc, (pd - .12 - .3) / 2)
                # an octagonal turret: shaft, cornice, a stepped cap and a finial ("062", "State 3")
                F.prism(C('mould'), octa(.46, cpin), CROWN['piers'], CROWN['piers'] + .75)
                F.prism(C('mould'), octa(.56, cpin), CROWN['piers'] + .75, CROWN['piers'] + .95)
                F.prism(C('mould'), octa(.44, cpin), CROWN['piers'] + .95, CROWN['tip'] - .4, taper=.3)
                F.prism(C('mould'), octa(.1, cpin), CROWN['tip'] - .4, CROWN['tip'])
            else:
                cpin = (uc, (pd - .3) / 2); r = .34 if uc0 == 10.2 else .2
                F.prism(C('mould'), sq(r, r, cpin), top, top + .55)
                F.prism(C('mould'), sq(r * .85, r * .85, cpin), top + .55, top + (2.2 if uc0 == 10.2 else 1.3), taper=0)
    # knights under canopies on the big piers
    # they stand at the third floor, between its windows ("Sydney-1a", "State 2"): a pierced corbel under them at the plain
    # band, the figure, a six-sided open lantern over him, and its stepped dome and finial at the fourth floor's sills
    for uc in (-3.4, 3.4):
        c = (uc, 0.74)
        F.prism(C('mould'), octa(.2, c), 14.3, 14.7, taper=2.2)                                 # corbel's pendant
        F.prism(C('mould'), octa(.46, c, 6), 14.7, 15.5, taper=1.0)                             # pierced corbel
        F.prism(C('mould'), [(c[0] + x, c[1] + y) for x, y in ellipse(0, 0, .36, .26, 10).exterior.coords[:-1]], 15.5, 17.9, taper=1.12)
        F.box(C('mould'), uc - .3, uc + .3, 15.6, 17.2, .86, 1.1)                              # his shield
        F.prism(C('mould'), octa(.17, (uc, c[1] + .02)), 17.9, 18.4)                            # helm
        F.prism(C('mould'), octa(.42, c, 6), 18.55, 19.6, taper=1.15)                           # the lantern
        F.prism(C('mould'), octa(.56, c, 6), 19.6, 19.8)                                        # its cornice
        F.prism(C('mould'), octa(.44, c, 6), 19.8, 20.3, taper=.6)                              # stepped dome
        F.prism(C('mould'), octa(.26, c, 6), 20.3, 20.75, taper=.35)
        F.prism(C('mould'), octa(.08, c, 6), 20.75, 21.05)                                      # finial
    # slender round ribs on the edges of the piers either side of each wing, from the fourth floor to capitals at the tenth
    # floor's window heads ("062"), which carry the eye up past the parapet line
    for u0, pd in ((3.4 + .68, .5), (10.2 - .5, .35)):
        for uc in (-u0, u0):
            c = (uc, pd + .02)
            F.prism(C('render'), octa(.15, c), 19.2, head(ROWS_WING - 1) - .2)
            F.prism(C('mould'), octa(.24, c), head(ROWS_WING - 1) - .2, head(ROWS_WING - 1) + .15)
            F.prism(C('mould'), octa(.17, c), head(ROWS_WING - 1) + .15, head(ROWS_WING - 1) + .75, taper=0)
            F.prism(C('mould'), octa(.21, c), 18.95, 19.2, taper=.7)
    # the beaded shafts, from beasts holding shields at the fourth floor up to finials over the parapet
    for kind, us in SHAFTS.items():
        for u in (mirrored(us) if kind == 'wing' else us):
            top = CROWN['top'] + .9 if kind == 'centre' else CORNICE + .4
            c = (u, .16)
            F.prism(C('render'), octa(.13, c, 6), 18.2, top)
            for z in np.arange(19.9, top - .3, 0.7): F.prism(C('mould'), octa(.2, c, 6), z, z + .24)
            F.prism(C('mould'), octa(.12, (u, .2), 6), 17.9, 18.95, taper=2.0)                 # the pendant under each beast
            F.prism(C('render'), [(u + x, .3 + y) for x, y in ellipse(0, 0, .3, .26, 8).exterior.coords[:-1]], 18.95, 20.3, taper=.75)
            F.box(C('mould'), u - .28, u + .28, 19.0, 19.95, .45, .62)                         # shield
            F.prism(C('mould'), octa(.16, (u, .38), 6), 20.3, 20.65)                            # head
            if kind == 'wing':                                                                  # the hooded figures on the wings' parapet
                F.prism(C('mould'), [(u + x, .16 + y) for x, y in ellipse(0, 0, .3, .26, 8).exterior.coords[:-1]], top, top + 1.0, taper=.7)
                F.prism(C('mould'), octa(.2, c, 6), top + 1.0, top + 1.45, taper=.3)
            else:
                F.prism(C('mould'), sq(.22, .22, c), top, top + 1.2, taper=0)

    # ---- the ground floor under the awning: the theatre's gilt faience entrance at the east end, the Art Deco front of 1937
    # in the middle, shopfronts to the west; all behind glass and in shadow but for what the awning's lamps light
    F.box(C('dark', DARK), -HALF + .3, HALF - .3, BASE, 5.7, -1.4, -0.7)
    for uc0, hw, pd in PIERS:
        for uc in (-uc0, uc0):
            if uc < 0 or uc0 == 13.67:
                F.box(C('gold'), uc - hw - .2, uc + hw + .2, BASE, AWNING[0], -0.3, pd + .12)
    gold = rect(-13.45, 0, -2.7, 5.45).difference(union_all([rect(-13.1, 0, -11.15, 3.0), rect(-8.85, 0, -4.95, 2.75)]))
    F.relief(C('gold'), gold, 0.06, -0.7)
    F.box(C('glass', GLASS), -13.1, -11.15, 0, 3.0, -0.6, -0.45); F.box(C('glass', GLASS), -8.85, -4.95, 0, 2.75, -0.6, -0.45)
    for k in range(1, 8): u = -8.85 + k * (3.9 / 8); F.box(C('frame'), u - .08, u + .08, -.1, 2.85, -0.47, -0.3)
    F.box(C('black'), -13.05, -11.2, 3.3, 5.05, -0.1, 0.18)                                     # STATE 2 bar's black panel
    F.box(C('black'), -8.95, -4.85, 4.0, 5.2, -0.1, 0.18)                                       # the STATE name board
    letters(F, C('chrome', LIT), 'STATE', -8.42, 4.27, .68, .5, .26, .3, .1)
    F.box(C('black'), -8.475, -5.325, 2.92, 3.84, -0.1, 0.22)                                   # the marquee (3,150 x 915 mm)
    mq = rect(-8.55, 2.82, -5.25, 3.94).difference(rect(-8.35, 3.02, -5.45, 3.74))
    F.relief(C('bulb', LIT), mq, 0.34, 0.1)
    for z in (3.1, 3.33, 3.56): F.box(C('letter', LIT), -8.1, -5.7, z, z + .15, 0.15, 0.38)
    deco = rect(-2.7, 0, 2.7, 5.45).difference(rect(-1.9, 0, 1.9, 3.3))
    F.relief(C('black'), deco, 0.05, -0.7)
    F.box(C('glass', GLASS), -1.9, 1.9, 0, 3.3, -0.6, -0.45)
    for u in (-2.3, -1.9, 1.9, 2.3): F.box(C('chrome'), u - .08, u + .08, 0.3, 5.2, 0.0, 0.17)
    for z in (3.6, 4.1, 4.6): F.box(C('chrome'), -1.7, 1.7, z, z + .16, 0.0, 0.17)
    for uc in (6.8, 12.05):                                                                    # shopfronts to the west
        hw = 2.55 if uc == 6.8 else 1.15
        F.relief(C('black'), rect(uc - hw - .05, 4.3, uc + hw + .05, 5.45), 0.05, -0.7)
        F.box(C('glass', GLASS), uc - hw, uc + hw, 0, 4.3, -0.6, -0.45)
        F.box(C('frame'), uc - hw, uc + hw, 0, .45, -0.6, -0.3)

    # ---- the awning: cantilevered on tie rods, a red fascia hung with lamps, a white pressed-metal soffit and chandeliers
    s0, s1, ad = AWNING
    F.box(C('soffit'), -HALF + .2, HALF - .2, s0, s1 - .25, 0.0, ad - .25)
    F.box(C('red_dark'), -HALF + .1, HALF - .1, s1 - .4, s1 - .15, -0.05, ad - .1)
    F.box(C('red'), -HALF, HALF, s0 - .05, s1, ad - .3, ad)                                    # fascia, 1.1 m
    F.box(C('red'), -HALF - .1, HALF + .1, s1 - .12, s1 + .08, ad - .4, ad + .1)
    F.box(C('bulb', LIT), -HALF + .05, HALF - .05, s0 - .2, s0 - .05, ad - .25, ad - .05)      # the row of lamps under it
    for u in np.linspace(-11.9, 11.9, 8):                                                     # the chandeliers hung from it ("Sydney-1a",
        c = (u, ad * .5)                                                                      # "State theater - panoramio"): drums of bulbs
        F.prism(C('soffit'), octa(.5, c, 10), s0 - .16, s0 + .02)                             # ceiling rose
        F.prism(C('gold'), octa(.09, c, 6), s0 - .25, s0 - .1)                                # stem
        F.prism(C('bulb', LIT), octa(1.05, c, 14), s0 - .62, s0 - .25)                        # the ring of bulbs
        F.prism(C('bulb', LIT), octa(.5, c, 14), s0 - .9, s0 - .62, taper=2.1)               # and the bowl under it
    rod = C('red')
    for u in (-13.3, -10.95, -3.9, 3.9, 10.95, 13.3):                                       # on the piers, from "062" and "Sydney-1a"
        rod.beam(F.P(u, 8.9, 0.05), F.P(u, s1 - .1, ad - .35), F.U, .16, .16)
        F.box(C('red'), u - .2, u + .2, 8.6, 9.2, -0.05, .14)                                 # its bracket on the wall

    # ---- the vertical sign: a red blade standing out from the pier, with STATE down both faces in white slab-serif capitals
    # (white faces, a red neon tube in each), a stack of chrome-and-neon bars at each end of the panel stepping out toward
    # the street, a red scroll on top and a stepped red bracket under it, hung on the pier. The letters fill the face, so
    # that they read from either end of Market Street; seen square from the front the sign is only its 0.6 m edge, as it is.
    su = SIGN['u']; d0, d1 = SIGN['d']; (b0, b1), (p0, p1), (c0, c1), w1 = SIGN['bands_low'], SIGN['panel'], SIGN['bands_high'], SIGN['w'][1]
    w0 = SIGN['w'][0]; dc = (d0 + d1) / 2; th = .3                                           # half its thickness
    blade = union_all([rect(d0, b0, d1, c1),                                                  # the panel and the bars' backing
                       Polygon([(d0, w0), (d0 + .5, w0), (d0 + .5, w0 + .5), (d0 + 1.0, w0 + .9), (d0 + 1.2, b0 - .55),
                                (d1 - .1, b0 - .3), (d1, b0), (d0, b0)]),                    # the stepped bracket below
                       rect(d0, c1, d0 + 1.05, w1 - .35), rect(d0 - .02, w1 - .35, d0 + 1.25, w1),     # the crest's post and cap
                       ellipse(d0 + 1.55, c1 + .85, .62, .62, 14).difference(ellipse(d0 + 1.55, c1 + .85, .34, .34, 10))
                       .intersection(rect(d0 + 1.0, c1 + .85, d1, w1))])                     # its scroll, curling to the street
    E = F.moved(u=su, turn=90); Wst = F.moved(u=su, turn=-90)
    E.relief(C('red'), blade, th, -th)
    nb = 5; bh = (b1 - b0) / nb
    for k in range(nb):                                                                       # the bars: chrome, edged in neon
        out_lo, out_hi = .45 - .07 * k, .17 + .07 * k                                         # stepping out toward the panel's ends
        z = b0 + k * bh; F.box(C('letter', LIT), su - th - .12, su + th + .12, z + .05, z + bh - .05, d0 + .15, d1 + out_lo)
        z = c0 + k * bh; F.box(C('letter', LIT), su - th - .12, su + th + .12, z + .05, z + bh - .05, d0 + .15, d1 + out_hi)
    lh = SIGN['letter']; lw = 1.42; pitch = (p1 - p0) / 5; top = p1 - (pitch - lh) / 2 - lh
    for S, sgn in ((E, 1), (Wst, -1)):
        letters(S, C('letter', LIT), 'STATE', sgn * dc - lw / 2, top, lh, lw, pitch - lh, th + .14, th - .1, vertical=True, stroke=.15)
    F.box(C('neon', LIT), su - .12, su + .12, p0, p1, d1 - .04, d1 + .16)                           # neon down the street edge

    # ================================================================ the theatre behind: the auditorium and stage under one roof,
    # the low strips beside it, the George Street arm
    lot = Polygon([ud(F, q) for q in LOT])
    P_ = lambda pts: Polygon([plan(F, e, n) for e, n in pts])
    west = lot.intersection(P_([(ARM_E, 60), (-90, 60), (-90, -20), (ARM_E, -20)]))
    south = lot.difference(west).intersection(P_([(9, SOUTH[0]), (-90, SOUTH[1]), (-90, -20), (9, -20)]))
    (ae, an), (de, dn) = AXIS; a0 = np.array(plan(F, ae, an)); nrm = np.array(plan(F, ae + dn, an - de)) - a0   # east of the axis
    ax = np.array(plan(F, ae + de, an + dn)) - a0
    sof = lambda u, d: (np.asarray(u) - a0[0]) * nrm[0] + (np.asarray(d) - a0[1]) * nrm[1]
    halfplane = lambda lo, hi: Polygon([tuple(a0 + ax * t + nrm * v) for t, v in ((-200, lo), (200, lo), (200, hi), (-200, hi))])
    rest = lot.difference(west).difference(south)
    ne = rest.intersection(halfplane(EAST_EAVE, 200)); aud = rest.difference(ne)
    aud = max(getattr(aud, 'geoms', [aud]), key=lambda g: g.area)
    # the roof: a flat top between the two creases the orthophoto shows, a long west slope (sunlit there) and a short steeper
    # east one to the eave over the lane
    def roof_top(u, d):
        s_ = sof(u, d)
        return np.maximum(AUD_TOP - W_SLOPE * np.maximum(-s_ - TOP_HALF, 0) - E_SLOPE * np.maximum(s_ - TOP_HALF, 0), AUD_EAVE)
    kinks = [-200, -TOP_HALF - (AUD_TOP - AUD_EAVE) / W_SLOPE, -TOP_HALF, TOP_HALF, 200]
    parts = [aud.intersection(halfplane(lo, hi)) for lo, hi in zip(kinks, kinks[1:])]
    parts = MultiPolygon([g for q in parts for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > .05])
    parts = set_precision(parts, 0.001)                                                       # so the parts' shared corners agree
    roofed(F, C('brick'), parts, lambda u, d: roof_top(u, d) - .45, BASE)
    roofed(F, C('deck'), parts, roof_top, lambda u, d: roof_top(u, d) - .45)
    # the low flat roofs: by the lane north-east of the eave, along the back of the lot, and the George Street arm
    for poly, top in ((ne, NE_TOP), (south, SOUTH_TOP), (west, ARM_TOP)):
        for g in getattr(poly, 'geoms', [poly]):
            if g.geom_type != 'Polygon' or g.area < 1: continue
            F.prism(C('brick'), g, BASE, top)
            F.prism(C('lead'), g.buffer(-.3, join_style=2), top - .3, top + .12)
    for e0, n0, e1, n1, h in [(-48.1, 7.1, -43.1, 12.1, 2.0), (-42.1, 2.1, -38.1, 9.6, 1.6)]:       # plant on the arm
        F.prism(C('plant'), P_([(e0, n0), (e1, n0), (e1, n1), (e0, n1)]), ARM_TOP, ARM_TOP + h)
    q = plan(F, *FAN); F.prism(C('plant'), octa(1.1, q, 10), NE_TOP, NE_TOP + 1.6)            # the fan housing by the lane
    F.prism(C('steel'), octa(.9, q, 10), NE_TOP + 1.6, NE_TOP + 1.8)
    for e, n in VENTS:                                                                        # the auditorium's round ventilators
        q = plan(F, e, n); z = float(roof_top(*q))
        F.prism(C('plant'), octa(.4, q), z - .3, z + .7); F.prism(C('plant'), octa(.62, q), z + .7, z + 1.05, taper=.45)
    # the steel frame on the roof where the auditorium meets the arm: an open braced cage on four posts with a stay running
    # down to the back roof, as the orthophoto shows it (with its shadow); what it once carried is not known (an early roof sign?)
    lat = C('lattice'); cs = [np.array(plan(F, e, n)) for e, n in FRAME]
    zb = [float(roof_top(*c)) if aud.contains(Polygon(sq(.05, .05, tuple(c)))) else ARM_TOP + .12 for c in cs]
    zt = max(zb) + FRAME_H
    for k in range(4):
        a, b = cs[k], cs[(k + 1) % 4]
        lat.beam(F.P(a[0], zb[k] - .2, a[1]), F.P(a[0], zt, a[1]), F.U, .22, .22)                # post
        lat.beam(F.P(a[0], zt, a[1]), F.P(b[0], zt, b[1]), UPV, .18, .18)                       # top ring
        lat.beam(F.P(a[0], zt - FRAME_H / 2, a[1]), F.P(b[0], zt - FRAME_H / 2, b[1]), UPV, .16, .16)
        lat.beam(F.P(a[0], zb[k] + .1, a[1]), F.P(b[0], zt - FRAME_H / 2, b[1]), UPV, .16, .16)     # braces
        lat.beam(F.P(a[0], zt - FRAME_H / 2, a[1]), F.P(b[0], zt, b[1]), UPV, .16, .16)
    s0_, s1_ = (np.array(plan(F, e, n)) for e, n in STAY)
    lat.beam(F.P(s0_[0], zt - FRAME_H / 2, s0_[1]), F.P(s1_[0], SOUTH_TOP + .1, s1_[1]), UPV, .2, .2)
    return p.models('State Theatre')


UPV = np.array([0., 0., 1.])
