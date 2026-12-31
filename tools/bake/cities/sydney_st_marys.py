"""St Mary's Cathedral, College Street, Sydney: a hand-built painted model.

William Wardell's cathedral (1866-1928; the southern spires 2000) stands on the ridge along the east side of Hyde Park, its
axis running north-south, so that its "west front" faces south over St Mary's Cathedral Square and its liturgical east end
faces north toward the Domain. What is modelled:
  the south front     three bays between full-height buttresses: the central portal (paired doors under a foiled tympanum,
                      six orders of mouldings, a gabled hood), a blind arcade, the rose window, a second arcade and the nave
                      gable; each tower a side portal, a two-light window, two louvred two-light belfry openings under gables,
                      a foiled parapet with corner pinnacles, an octagonal stone spire with lucarnes, and an octagonal turret
                      at its outer corner rising to a pinnacle
  the nave and choir  eight bays south of the crossing and six north of it: aisles with traceried windows between stepped
                      buttresses and a battlemented parapet, low metal skillion roofs; flying buttresses leaping from pinnacled
                      piers to the clerestory; the clerestory windows framed by gables with finials, small pinnacles between
                      them, a deep parapet frieze; the steep slate roof with its gablet vents in pairs, alternately high and low
  the transepts       short arms with gabled fronts flanked by pinnacled turrets: a gabled portal, a rose window and a two-light
                      window in the gable; two clerestory bays a side and lower parapeted transept aisles
  the crossing tower  square, one tall storey over the ridge: two gabled, louvred two-light belfry openings a face with a
                      slender pinnacle between, a parapet, and octagonal corner turrets ending in crocketed pinnacles
  the north end       the great window of eight lights, the gable over it, the deep stepped buttresses either side and the
                      aisles' parapeted gables; to the west, chapels on the line of the transept front; to the east the sacristy
                      suite under its twin steep slate roofs, hipped over two faceted bays at the north
  around it           the porches on the west (gabled) and east (polygonal) sides of the nave; the promenade along the east side
                      on its arcade over the crypt entrance; the podium, the flight of steps down to the square between the
                      pedestals of the two bronze statues, and the side terraces
  the Chapter Hall    the 1840s hall 34 m east of the sacristy (part of the same heritage listing): two storeys of stone under
                      a steep slate roof, parapeted gables, a bellcote on the south gable and a castellated porch on the north

Sources and what was taken from each:
  OpenStreetMap       way 16749128 (the cathedral, fetched December 2026), way 633200259 (the Chapter Hall). The axis runs 6.5
                      degrees east of north (fitted to the outline's long edges). Plans are metres in the building's own grid:
                      a northward along the axis from ORIGIN (a node in the middle of the outline's south edge), b eastward.
                      The outline's south edge (a = 0) is the podium's; the front itself stands at a = 3.4 (orthophoto).
  NSW 5 m elevation   the square before the steps 25.0 to 25.1 m AHD; College Street at the west wall 25.6 (south) rising to
                      29.25 (north end); the east side falls to 22.8-23.2 (by the crypt arcade) and 28.4-29.0 at the sacristy;
                      the Chapter Hall's ground 19.6 to 24.7.
  NSW orthophoto      (10.8 px/m) the plan: the front at a = 3.4, the spires over b = +-8.4, the nave ridge on b = 0 and its
                      eaves at +-5.0, the transept roof over a = 60.6-71.9 and its fronts at b = +-19.1, the transept aisles and
                      west chapels to b = -19.1 between a = 54 and 89.6, the podium, the two flights of steps and the terraces.
  Urbis, Conservation Management Plan, St Mary's Cathedral & Chapter Hall (May 2023, City of Sydney DA): its description of
                      the exterior (quoted in the docstrings below), "37 steps", the spire frames 27 m high and 6 m across,
                      and the measured north, south, east and west elevations of its Figures 252-253, from which every height
                      not published is read (see below).
  Wikipedia (December 2026): length 107 m; the roof 30.3 m above the nave and choir (Candalepas Associates' DA drawings, 2023);
                      the crossing tower's pinnacles 46 m above the floor (the CMP: "some 46m above the ground"); the spires
                      74.6 m, completed 2000.
  photographs         Wikimedia Commons: "St Mary's Cathedral from the north-west" (the north end, the crossing tower and the
                      spires in afternoon sun), "StMary Cathedral in Sydney" (from Sydney Tower: the whole west side, the aisle
                      roofs, flyers, dormer vents, the west transept and porch), "The south facing main front of St Mary's
                      Cathedral" (the front from the square), and others of the north and north-west.
Published: length 107 m (the model's front to north end: 105.8 m to the north wall's face, 107 with its buttresses and plinth);
ridge 30.3 m over the floor; crossing pinnacles 46 m; spires 74.6 m. The spires' height is taken from the foot of the steps
(the square, RL 25.1), which the south elevation's two levels (RL 29.1 at the top of the steps, 25.1 at their foot) and its
proportions bear out: tip RL 99.7. Measured off the CMP's elevations (to about 0.4 m; their scale fixed by the ridge and the
plan's length, which agree within 2 per cent): every other height, the bay lines (eight nave bays of 5.85 m, six choir bays
of 5.9 m, the crossing 11.5 m square), window sizes and the towers. The floor is taken at RL 29.4 (the top of the steps 29.1;
the ground at the north end 29.25). Estimates (no source shows them; to about a metre): the promenade on the east side 4 m
wide, the sacristy's ridges and the link's roof, the porches' depths, the Chapter Hall's heights.
Where sources disagree: OpenStreetMap's west chapels run to a = 89.6, the elevation's bay line is 88.5, which is used. The
brief and Wikipedia speak of a rose in each transept; the CMP lists rose windows in the south and west walls and describes
the transept fronts as echoing the south front "with a large rose window above"; both transepts are given one.

Revised December 2026 against a sharp sunlit photograph of the west transept front taken square on from College Street
(supplied with the request): the transept fronts recomposed (square stepped turrets turning octagonal under crocketed
pinnacles, a portal of six orders under a steep weathered gable with roundel and cross, a glazed traceried tympanum over a
square-headed door, a lesser gabled doorway in each flanking bay, strings, a rose of a centre and a ring of circles in a bold
moulded surround, a three-light traceried gable window); the same portal design carried to the south front; aisle windows
widened to three lights with geometric heads; clerestory windows given tracery and the parapet pierced; flyers added beside
the transept turrets; the roofs re-coloured to the present grey slate with its lattice of paler lozenges and little dark
triangular vents; the stone warmed and lightened and the weathered copings made paler and greyer, both matched to that
photograph; the broad steps with lamp piers, the statue of St Mary MacKillop and the fence along College Street added.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.ops import unary_union
from cities.sydney_landmarks import wind_outward
from cities.painted import Paint, Wall, ellipse
from cities.heritage import PAINT, LIT, DARK, GLASS, DOOR, LEAD

ORIGIN = (151.2132647, -33.8717256)   # node of OSM way 16749128, the middle of its south edge (lon, lat)
AX = 6.5                               # the axis, degrees east of north
AC = 65.25                             # the crossing's middle, a
CH_SW = (151.2140634, -33.8712189)     # the Chapter Hall's south-west corner, OSM way 633200259 (a 64.2, b 67.1)

# levels, metres AHD
FLOOR = 29.4        # the cathedral's floor
PODIUM = 29.1       # the top of the steps (the south elevation's RL)
SQUARE = 25.1       # their foot, the square (RL; the elevation model 25.0-25.1)
FOUND = 20.3        # every wall goes down to here: 2.5 m under the lowest ground at the building (22.8, east of the nave)
SPIRE_TIP = 99.7    # the spires' crosses: 74.6 m (published) over the square
CH_FLOOR, CH_FOUND = 23.0, 17.0       # the Chapter Hall's ground floor and footing (ground 19.6 to 24.7 round it)

# plan, metres in the grid (a north, b east)
FRONT, NORTH = 3.4, 107.9            # the south front's face (orthophoto) and the north wall's, its buttresses and plinth
                                     # standing out to the outline's north edge at 109.2 (OSM)
NAVE, AISLE, TRANS = 5.6, 12.2, 19.1  # half-widths: clerestory face, aisle wall face, transept fronts
TW = 5.75                            # half-width of the crossing and the transept arms
SKIN = 0.625                         # the depth of every window's reveal: the wall face stands this far before the core
NAVE_BAYS = [13.4, 19.0, 24.9, 30.8, 36.7, 42.5, 48.3, 54.0, 59.5]    # bay lines south of the crossing (the west elevation)
CHOIR_BAYS = [71.0, 76.7, 82.6, 88.5, 94.4, 100.3, 106.2]             # and north of it
TOWER = (4.75, 12.2, 3.4, 13.4)      # each south tower: |b| from, to; a from, to
SPIRE = (8.2, 8.475, 2.6, 66.0)      # the spire's axis (a, |b|), half its width across flats, its foot (RL)
TURRET = (4.5, 13.1, 1.5)            # the octagonal turrets at the front's outer corners: a, |b|, half across flats

# heights over the floor (the CMP's elevations)
H = dict(plinth=1.25, aisle_win=(4.4, 8.0, 10.6), aisle=13.0, aisle_par=13.75, merlon=14.4, aisle_roof=14.9,
         cler_win=(15.8, 18.6, 20.6), cler=22.0, cler_par=23.0, gable=25.0, ridge=30.3,
         tower=38.8, tower_par=39.8, cross_pin=46.0)

STONE = '#d8af7a'          # Pyrmont sandstone: a warm golden ochre, matched to the sunlit transept front in the 2026 photograph
                           # (the renderer darkens a lit wall to about 0.85 of this, a shaded one to 0.6)
STONE_DARK = '#b8966b'     # its plinths, the podium and the backs of things, weathered
STONE_LIGHT = '#d6cbb2'    # the weathered work: copings, offsets, the portal gables, pinnacles, tracery, paler and greyer
SPIRE_STONE = '#d7c4a0'    # the 2000 spires' Gosford stone, paler and cooler than the old work (the north-west photograph)
SLATE = '#9a9fa4'          # the steep roofs: grey slate (the roofs relaid in the 2010s; older photographs show them darker)
LOZENGE = '#bec2c5'        # the paler slates laid in a lattice of lozenges over them (the 2026 photograph)
VENT = '#2e3033'           # the fronts of the little triangular vents, dark
METAL = '#a7adaa'          # the aisles' low skillion roofs: pale sheet metal (the photograph from Sydney Tower), mostly hidden
STAINED = '#2c3044'        # stained glass by day, deep blue-grey
BRONZE = '#4a4236'         # the statues of Cardinal Moran and Archbishop Kelly
LOUVRE = '#3a3330'         # stone louvres in the belfry openings, in their own shadow
IRON_GREEN = '#2f4a3c'     # the lamps' posts and lanterns and the fence, painted a dark green (the 2026 photograph)


class Fr:
    """The grid on the map: P(a, b, z), boxes and prisms in it, and Walls standing in it."""
    def __init__(s): s.G = Wall(*ORIGIN, AX + 180, 0.0)          # u = b, w = z, d = -a
    def P(s, a, b, z): return s.G.P(b, z, -np.asarray(a, 'f8'))
    def box(s, m, a0, a1, b0, b1, z0, z1):
        s.G.box(m, min(b0, b1), max(b0, b1), min(z0, z1), max(z0, z1), -max(a0, a1), -min(a0, a1))
    def prism(s, m, pts, z0, z1, taper=1.0, about=None):
        s.G.prism(m, [(b, -a) for a, b in pts], z0, z1, taper, None if about is None else (about[1], -about[0]))
    def face(s, side, at):
        """A Wall in the plane a = at (S, N) or b = at (W, E), facing that way: d is the distance out of the plane."""
        return {'S': lambda: s.G.moved(d=-at), 'N': lambda: s.G.moved(d=-at, turn=180),
                'W': lambda: s.G.moved(u=at, turn=90), 'E': lambda: s.G.moved(u=at, turn=-90)}[side]()
    def solid(s, m, pts, faces):
        pts = np.asarray(pts, 'f8'); V = s.P(pts[:, 0], pts[:, 1], pts[:, 2]).reshape(-1, 3)
        F = np.asarray(faces, 'i8').reshape(-1, 3); m.add(V, wind_outward(V, F))
    def hexa(s, m, q):
        """A six-faced solid on eight (a, b, z) corners: a bottom quad then the top quad above it, in the same order."""
        s.solid(m, q, [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7])
    def wedge(s, m, q):
        """A triangular prism on six (a, b, z) corners: one triangle and then the other, in the same order."""
        s.solid(m, q, [0, 2, 1, 3, 4, 5, 0, 1, 4, 0, 4, 3, 1, 2, 5, 1, 5, 4, 2, 0, 3, 2, 3, 5])


class Side:
    """One long face of a vessel: u along it, t out from the vessel's axis, z RL. kind E and W are the nave's and choir's
    sides (u = a), N and S the transept arms' faces toward the north and south (u = b, t measured from a = AC)."""
    def __init__(s, fr, kind): s.fr, s.k = fr, kind
    def ab(s, u, t): return {'E': (u, t), 'W': (u, -t), 'N': (AC + t, u), 'S': (AC - t, u)}[s.k]
    def box(s, m, u0, u1, t0, t1, z0, z1):
        a0, b0 = s.ab(u0, t0); a1, b1 = s.ab(u1, t1); s.fr.box(m, a0, a1, b0, b1, z0, z1)
    def P(s, u, t, z): a, b = s.ab(u, t); return (a, b, z)
    def face(s, t0):
        """The Wall in the plane t = t0 (d = t - t0), and the sign of its u against ours."""
        a, b = s.ab(0.0, t0)
        return {'E': (s.fr.face('E', b), 1), 'W': (s.fr.face('W', b), -1), 'N': (s.fr.face('N', a), -1), 'S': (s.fr.face('S', a), 1)}[s.k]
    def sect(s, u0):
        """The Wall across the face at u = u0 (draw in it and extrude both ways in d): its u is st * t + off."""
        a, b = s.ab(u0, 0.0)
        return {'E': (s.fr.face('S', a), 1, 0.0), 'W': (s.fr.face('S', a), -1, 0.0), 'N': (s.fr.face('E', b), 1, AC), 'S': (s.fr.face('E', b), -1, AC)}[s.k]
    def section(s, m, u0, poly_tz, half):
        """A solid whose outline in (t, z) is poly_tz, `half` either side of u = u0: a buttress, a flyer."""
        F, st, off = s.sect(u0); s_ = Polygon([(st * t + off, z) for t, z in poly_tz.exterior.coords])
        F.relief(m, s_, half, -half)


def pointed(uc, w0, ws, h, rise, n=4):
    """An opening `h` either side of uc from w0 up, springing at ws into a pointed arch `rise` high (equilateral when rise
    is h * 1.73)."""
    if rise >= h:
        c = (rise * rise - h * h) / (2 * h); r = h + c; a = math.acos(c / r)
        right = [(uc - c + r * math.cos(t), ws + r * math.sin(t)) for t in np.linspace(0, a, n)]
    else:
        right = [(uc + h * math.cos(t), ws + rise * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)]
    left = [(2 * uc - u, w) for u, w in right[::-1]]
    return Polygon([(uc - h, w0), (uc + h, w0)] + right + left[1:])


def span(su, u0, u1): return (min(su * u0, su * u1), max(su * u0, su * u1))


def skin(W, wall, glass, outline, holes=(), deep=(), t=SKIN):
    """A wall face in Wall W, `t` deep before the core: its openings cut through, glass set 0.5 back in each of `holes`
    (stained glass) and a dark recess 0.5 back in each of `deep` (doorways, louvres): (polygon, mesh) pairs for deep."""
    cut = unary_union(list(holes) + [h for h, _ in deep]) if (holes or deep) else None
    W.relief(wall, outline.difference(cut) if cut is not None else outline, 0.0, -t)
    for h in holes: W.relief(glass, h.buffer(0.125, join_style=2), -0.5, -t - 0.125)
    for h, m in deep: W.relief(m, h.buffer(0.125, join_style=2), -0.5, -t - 0.125)


def mould(W, m, holes, w=0.22, d=0.125):
    """A moulding round the head of each opening, standing out of the face."""
    for h in holes:
        x0, y0, x1, y1 = h.bounds; ws = y0 + (y1 - y0) * 0.55
        W.relief(m, h.buffer(w, join_style=2).difference(h).intersection(rect(x0 - 1, ws, x1 + 1, y1 + 1)).simplify(0.2), d, -0.0625)


def mullions(W, m, h, lights, head=False):
    """Stone mullions in a pointed opening, standing in front of its glass. head: a circle in the head over the lights
    (geometric tracery); head='full' also gives each light its own pointed head (kept for the fronts seen close)."""
    x0, y0, x1, y1 = h.bounds; lw = (x1 - x0) / lights; ws = y0 + (y1 - y0) * 0.62
    bars = [rect(x0 + k * lw - 0.1, y0, x0 + k * lw + 0.1, ws + (0.0 if head else 0.0)) for k in range(1, lights)]
    if head and lights > 1:
        c = ((x0 + x1) / 2, ws + (y1 - ws) * 0.5); r = min((x1 - x0) * 0.26, (y1 - ws) * 0.4)
        bars.append(Point(c).buffer(r, 2 if head is True else 3).difference(Point(c).buffer(r - 0.18, 2 if head is True else 3)))
        if head == 'full':                                   # each light's own pointed head
            for k in range(lights):
                a0 = x0 + k * lw
                bars.append(pointed(a0 + lw / 2, ws - lw * 0.7, ws - lw * 0.7, lw / 2, lw * 0.7, 3).exterior.buffer(0.09, cap_style=2, join_style=2))

    g = unary_union(bars).intersection(h)
    if not g.is_empty: W.relief(m, g, -0.125, -0.375)


def rose(W, m, uc, wc, r, spokes=12):
    """A rose window's stone: a bold surround of two concentric mouldings with a sunk band between, and tracery of a centre
    and a ring of circles joined by spokes, in bars 0.25 m thick so it reads at a distance, in front of the glass."""
    ring = lambda c, r0, r1, n=6: Point(c).buffer(r1, n).difference(Point(c).buffer(r0, n))
    W.relief(m, ring((uc, wc), r, r + 0.45, 4), 0.4375, -0.0625)                 # the inner moulding, deep
    W.relief(m, ring((uc, wc), r + 0.7, r + 1.0, 4), 0.3125, -0.0625)            # the outer, with the wall's shadow between
    k = spokes // 2 if spokes > 8 else spokes; rc = r * 0.6; rr = min(r * 0.3, math.pi * rc / k * 0.85)   # a centre and a ring of k circles, apart
    parts = [ring((uc, wc), r * 0.2, r * 0.2 + 0.26, 3), ring((uc, wc), r - 0.26, r + 0.01, 4)]
    for i in range(k):
        t = 2 * math.pi * (i + 0.5) / k; c = (uc + rc * math.cos(t), wc + rc * math.sin(t))
        parts.append(ring(c, rr - 0.24, rr, 2))
        t2 = 2 * math.pi * i / k
        parts.append(LineString([(uc + r * 0.2 * math.cos(t2), wc + r * 0.2 * math.sin(t2)), (uc + r * math.cos(t2), wc + r * math.sin(t2))]).buffer(0.13, cap_style=2))
    g = unary_union(parts).intersection(Point(uc, wc).buffer(r + 0.01, 4))
    import shapely
    g = shapely.set_precision(g.buffer(-0.075, join_style=2).buffer(0.075, join_style=2).simplify(0.03), 0.02)
    W.relief(m, g, -0.125, -0.375)                          # opened: no slivers or point contacts


def gable_relief(W, m, uc, w0, half, apex, d0, d1, cut=None):
    """A gable standing on a face: the triangle from (uc - half, w0) to (uc + half, w0) up to apex."""
    g = Polygon([(uc - half, w0), (uc + half, w0), (uc, apex)])
    if cut is not None: g = g.difference(cut)
    W.relief(m, g, d0, d1)


def pinnacle(fr, m, a, b, z0, z1, r, n=4, shaft=0.45, cap=None):
    """A pinnacle: a shaft of n sides (square, or octagonal) `r` from its axis to its flats, then a spirelet to z1."""
    k = math.pi / n; R = r / math.cos(k)
    ring = [(a + R * math.cos(k + 2 * k * i), b + R * math.sin(k + 2 * k * i)) for i in range(n)]
    zs = z0 + (z1 - z0) * shaft
    fr.prism(m, ring, z0, zs)
    if n > 4: fr.prism(cap or m, [(a + (x - a) * 1.18, b + (y - b) * 1.18) for x, y in ring], zs, zs + 0.25)   # a collar
    fr.prism(cap or m, [(a + (x - a) * 1.12, b + (y - b) * 1.12) for x, y in ring] if n == 4 else ring, zs + (0.25 if n > 4 else 0.0), z1, taper=0.0, about=(a, b))


def octagon(a, b, half):
    R = half / math.cos(math.pi / 8)
    return [(a + R * math.cos(math.pi / 8 + i * math.pi / 4), b + R * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]


def st_marys():
    p = Paint(); fr = Fr()
    C = dict(stone=p(STONE), dark=p(STONE_DARK), light=p(STONE_LIGHT), slate=p(SLATE), vent=p(VENT, DARK), metal=p(METAL),
             glass=p(STAINED, GLASS), door=p(DOOR, DARK), louvre=p(LOUVRE, DARK), spire=p(SPIRE_STONE), bronze=p(BRONZE), lead=p(LEAD), lozenge=p(LOZENGE),
             iron=p(IRON_GREEN), lamp=p('#ffe2a8', LIT))
    cores(fr, C)
    for k in 'WE':
        vessel(fr, C, Side(fr, k), NAVE_BAYS, NAVE, AISLE, aisle_bays=range(0, 7), flyers=NAVE_BAYS[1:8], windows=range(0, 7))
        vessel(fr, C, Side(fr, k), CHOIR_BAYS, NAVE, AISLE, aisle_bays=range(3, 6) if k == 'W' else range(4, 6),
               flyers=CHOIR_BAYS[1:6], windows=range(0, 6))
    for k in 'SN':
        for sb in (-1, 1):
            transept_arm(fr, C, Side(fr, k), sb)
    roofs(fr, C)
    south_front(fr, C)
    transept_fronts(fr, C)
    crossing_tower(fr, C)
    north_end(fr, C)
    annexes(fr, C)
    forecourt(fr, C)
    chapter_hall(fr, C)
    return p.models("St Mary's Cathedral")


# ------------------------------------------------------------------ the cores: masses behind every face
def cores(fr, C):
    """The solid masses the faces are laid on, each SKIN behind its face: the nave and choir between the clerestories, the
    aisles, the transept arms, the transept aisles and west chapels."""
    m, zc = C['stone'], FLOOR + H['cler']
    fr.box(m, FRONT + 2.1, NORTH - SKIN, -(NAVE - SKIN), NAVE - SKIN, FOUND, zc)            # nave, crossing and choir, behind
                                                                                             # the depth of the south portal
    fr.box(m, AC - TW + SKIN, AC + TW - SKIN, -(TRANS - 1.625), TRANS - 1.625, FOUND, zc)     # the transept arms, behind the
    for s in (-1, 1):                                                                           # depth of their portals
        fr.box(m, AC - TW + SKIN, AC - 3.3, s * (TRANS - 1.625), s * (TRANS - SKIN), FOUND, zc)
        fr.box(m, AC + 3.3, AC + TW - SKIN, s * (TRANS - 1.625), s * (TRANS - SKIN), FOUND, zc)
        fr.box(m, AC - 3.3, AC + 3.3, s * (TRANS - 1.625), s * (TRANS - SKIN), FLOOR + 9.0, zc)
    za = FLOOR + H['aisle']
    for s in (-1, 1):
        fr.box(m, TOWER[3], NORTH - SKIN, s * (NAVE - 1), s * (AISLE - SKIN), FOUND, za)      # aisles
        fr.box(m, 54.0, AC - TW + SKIN, s * (AISLE - 1), s * (TRANS - SKIN), FOUND, za)         # transept aisles
        fr.box(m, AC + TW - SKIN, 76.7, s * (AISLE - 1), s * (TRANS - SKIN), FOUND, za)
    fr.box(m, 76.7, 88.5 - SKIN, -(AISLE - 1), -(TRANS - SKIN), FOUND, za)                      # west chapels


# ------------------------------------------------------------------ one side of the nave or choir
def vessel(fr, C, S, lines, tc, ta, aisle_bays, flyers, windows, roof=None):
    """One side of a vessel between bay lines `lines` (u): the clerestory face at t = tc with a window in each bay and a
    gable over it, a parapet frieze, small pinnacles on the bay lines; flying buttresses on piers at the aisle wall (t = ta)
    on the lines `flyers`; the aisle's outer wall with windows, stepped buttresses and battlements in `aisle_bays`; the
    aisle's skillion roof the whole length. The CMP: "deep stepped wall buttresses, with flying buttresses leaping over the
    aisle roofs, and the battlemented parapets of the aisles themselves. Above these, the large clerestory windows of the
    nave are framed by gables with crockets, finials, and ornate spandrels. The nave parapet is in the form of a deep and
    highly decorative frieze."""
    u0, u1 = lines[0], lines[-1]; zc, zp, za = FLOOR + H['cler'], FLOOR + H['cler_par'], FLOOR + H['aisle']
    # the clerestory face, from under the aisle roof to the parapet, with its windows
    W, su = S.face(tc); sill, spring, apex = (FLOOR + x for x in H['cler_win'])
    holes = [pointed(su * (a + b) / 2, sill, spring, 1.4, apex - spring) for i, (a, b) in enumerate(zip(lines, lines[1:])) if i in windows]
    lo, hi = span(su, u0, u1)
    skin(W, C['stone'], C['glass'], rect(lo, za - 0.5, hi, zc), holes)
    for h in holes: mullions(W, C['light'], h, 3, head=True)       # (their heads are under the gables, so no hood)
    # the parapet frieze: a band of blind quatrefoils (as square sinkings) under a coping, and the gables over the windows
    pierce = unary_union([Polygon([(x - 0.3, zc + 0.2), (x + 0.3, zc + 0.2), (x, zc + 0.75)]) for x in np.arange(lo + 0.6, hi - 0.3, 1.5)])   # the pierced parapet
    W.relief(C['stone'], rect(lo, zc, hi, zp - 0.25).difference(pierce), 0.125, -SKIN)
    W.relief(C['light'], rect(lo, zc - 0.25, hi, zc), 0.25, 0.0625)
    W.relief(C['light'], rect(lo - 0.1, zp - 0.25, hi + 0.1, zp), 0.25, -SKIN)
    for h in holes:
        x0, _, x1, _ = h.bounds; xc = (x0 + x1) / 2
        cut = h.buffer(0.25, join_style=2).simplify(0.25); g0, g1 = apex - 0.4, FLOOR + H['gable']
        gable_relief(W, C['stone'], xc, g0, 2.0, g1, 0.25, -1.0, cut=cut)              # the gable, wall-coloured
        W.relief(C['light'], Polygon([(xc - 2.15, g0 - 0.1), (xc + 2.15, g0 - 0.1), (xc, g1 + 0.3)]).difference(      # its coping
            Polygon([(xc - 1.7, g0 - 0.1), (xc + 1.7, g0 - 0.1), (xc, g1 - 0.25)])).difference(cut), 0.4375, -1.0)
        a, b, _ = S.P(su * xc, tc + 0.3, 0)
        cross(S.fr, C['light'], a, b, g1 + 0.2, 1.0, along='a' if S.k in 'EW' else 'b')
    for u in lines[1:-1]:                                    # small pinnacles on the bay lines, rising from the clerestory face
        a, b, _ = S.P(u, tc + 0.15, 0)
        pinnacle(S.fr, C['light'], a, b, apex - 1.6, FLOOR + 24.6, 0.3)
    # flying buttresses: a pier on the aisle wall rising over the aisle roof to a pinnacle, and the flyer from it to the
    # clerestory, its top straight and its soffit a quarter arch
    for u in flyers:
        z0, z1 = FLOOR + 16.2, FLOOR + 19.2                  # the flyer's soffit at the pier, and the pier's top
        pier = Polygon([(ta - 0.9, za - 0.3), (ta + 0.75, za - 0.3), (ta + 0.75, z1), (ta - 0.9, z1)])
        S.section(C['stone'], u, pier, 0.5)
        S.section(C['light'], u, Polygon([(ta - 0.95, z1), (ta + 0.8, z1), (ta + 0.8, z1 + 0.3), (ta - 0.95, z1 + 1.0)]), 0.55)  # weathered top
        a, b, _ = S.P(u, ta - 0.3, 0)
        pinnacle(S.fr, C['light'], a, b, z1 + 0.6, FLOOR + 23.6, 0.5, shaft=0.35)
        L = ta - 0.9 - tc; zt0, zt1 = FLOOR + 18.6, FLOOR + 21.2
        soffit = [(ta - 0.9 - L * (1 - math.cos(x)), z0 + 2.9 * math.sin(x)) for x in np.linspace(0, math.pi / 2, 5)]
        S.section(C['stone'], u, Polygon(soffit + [(tc - 0.3, z0 + 2.9), (tc - 0.3, zt1), (ta - 0.9, zt0)]), 0.3)
        S.section(C['light'], u, Polygon([(ta - 0.9, zt0), (tc - 0.3, zt1), (tc - 0.3, zt1 + 0.3), (ta - 0.9, zt0 + 0.3)]), 0.375)  # its pale coping
    # the aisle's outer wall, its windows, buttresses and battlements
    if aisle_bays:
        A, sa = S.face(ta); w0, ws, wa = (FLOOR + x for x in H['aisle_win'])
        runs = []
        for i in aisle_bays:
            a, b = lines[i], lines[i + 1]
            if runs and abs(runs[-1][1] - a) < 1e-6: runs[-1][1] = b
            else: runs.append([a, b])
        for r0, r1 in runs:
            lo, hi = span(sa, r0, r1)
            ah = [pointed(sa * (lines[i] + lines[i + 1]) / 2, w0, ws, 1.5, wa - ws, 4) for i in aisle_bays if r0 <= lines[i] < r1]
            skin(A, C['stone'], C['glass'], rect(lo, FOUND, hi, za), ah)
            mould(A, C['light'], ah)
            for h in ah: mullions(A, C['light'], h, 3, head=True)
            A.relief(C['dark'], rect(lo - 0.05, FOUND, hi + 0.05, FLOOR + H['plinth']), 0.25, -0.5)                  # the plinth
            A.relief(C['light'], rect(lo, w0 - 0.35, hi, w0 - 0.1), 0.1875, -0.0625)                                 # sill course
            A.relief(C['light'], rect(lo - 0.1, za, hi + 0.1, za + 0.3), 0.25, -SKIN)                               # the parapet's string
            A.relief(C['stone'], rect(lo, za + 0.3, hi, FLOOR + H['aisle_par']), 0.125, -0.5)
            n = max(1, int(round((hi - lo) / 1.1)))
            for k in range(n):
                x = lo + (k + 0.5) * (hi - lo) / n
                A.relief(C['stone'], rect(x - 0.3, FLOOR + H['aisle_par'], x + 0.3, FLOOR + H['merlon']), 0.125, -0.5)
            for u in [l for l in lines if r0 - 1e-6 <= l <= r1 + 1e-6]:      # the stepped buttresses on the bay lines
                prof = Polygon([(ta - 0.2, FOUND), (ta + 1.6, FOUND), (ta + 1.6, FLOOR + 5.2), (ta + 1.15, FLOOR + 5.8),
                                (ta + 1.15, FLOOR + 10.6), (ta + 0.75, FLOOR + 11.2), (ta + 0.75, FLOOR + H['aisle_par']), (ta - 0.2, FLOOR + H['aisle_par'])])
                S.section(C['stone'], u, prof, 0.55)
    # the aisle roof: a skillion of pale metal from under the clerestory windows down to the parapet
    t0, t1 = tc - 0.1, ta - 0.55; z0, z1 = FLOOR + H['aisle_roof'], za - 0.1
    if roof is not None: u0, u1 = roof
    q = [S.P(u0, t0, z0 - 0.3), S.P(u1, t0, z0 - 0.3), S.P(u1, t1, z1 - 0.3), S.P(u0, t1, z1 - 0.3),
         S.P(u0, t0, z0), S.P(u1, t0, z0), S.P(u1, t1, z1), S.P(u0, t1, z1)]
    S.fr.hexa(C['metal'], q)


def transept_arm(fr, C, S, sb):
    """One face of a transept arm (S toward the south, N toward the north) on the west (sb -1) or east (+1): two clerestory
    bays over the transept aisle, which runs from the nave aisle's wall out to the transept front; a flyer between the bays.
    The east arm's north aisle is against the sacristy, so has no windows."""
    lines = sorted([sb * TW, sb * AISLE, sb * TRANS]); ta = (AC - 54.0) if S.k == 'S' else (76.7 - AC)
    outer = 0 if sb < 0 else 1
    vessel(fr, C, S, lines, TW, ta, aisle_bays=[] if (S.k == 'N' and sb > 0) else [outer], flyers=[sb * AISLE, sb * (TRANS - 1.0)],
           windows=[0, 1], roof=sorted([sb * AISLE, sb * (TRANS - 0.3)]))


def prism_solid(fr, m, front, back):
    """A solid between two convex polygons of (a, b, z) points, the same count, back behind front."""
    n = len(front); f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)]
    f += [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)]
    fr.solid(m, list(front) + list(back), f)


def slope(S, h, zc, zr):
    """A roof slope on Side S as a map from (u, q, d) to (a, b, z): u along the roof, q up the slope from its eaves at t = h,
    z = zc to the ridge (t = 0, z = zr), d out of it. Returns the map and the slope's length."""
    dz = zr - zc; Q = math.hypot(h, dz)
    return (lambda u, q, d: S.P(u, h * (1 - q / Q) + d * dz / Q, zc + dz * q / Q + d * h / Q)), Q


def lattice(S, m, h, zc, zr, u0, u1, cell=1.75, rows=7, w=0.2):
    """The lozenges of paler slate on a slope: two families of diagonal bands, each a thin closed solid standing 0.1 out
    of the slate (and sunk 0.05 into it), clipped to the slope between u0 and u1."""
    P, Q = slope(S, h, zc, zr); hq = Q / rows; box = rect(u0 + 0.15, 0.2, u1 - 0.15, Q - 0.2)
    for sg in (-1, 1):
        k0, k1 = math.floor(u0 / cell - rows) - 1, math.ceil(u1 / cell + rows) + 1
        for k in range(k0, k1):
            line = LineString([(k * cell, 0.0), ((k + sg * rows) * cell, Q)])
            g = line.buffer(w / 2, cap_style=2).intersection(box)
            if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.02: continue
            pts = list(g.exterior.coords)[:-1]
            prism_solid(S.fr, m, [P(u, q, 0.1) for u, q in pts], [P(u, q, -0.05) for u, q in pts])


def vent(S, m, dark, h, zc, zr, u, z, w=0.38, tall=1.05):
    """One of the little sharp triangular vents on a slope: a slate prism standing out of it with a dark triangular front."""
    t = h * (zr - z) / (zr - zc) + 0.05; back = t - 1.0 * tall * h / (zr - zc) - 0.6
    front = [S.P(u - w, t, z), S.P(u + w, t, z), S.P(u, t, z + tall)]
    prism_solid(S.fr, m, front, [S.P(x, back, y) for x, y in ((u - w, z), (u + w, z), (u, z + tall))])
    inner = [(u - w * 0.55, z + 0.12), (u + w * 0.55, z + 0.12), (u, z + tall * 0.72)]
    prism_solid(S.fr, dark, [S.P(x, t + 0.1, y) for x, y in inner], [S.P(x, t - 0.05, y) for x, y in inner])


# ------------------------------------------------------------------ the roofs
def roofs(fr, C):
    """The steep slate roofs, the same height the whole length (30.3 m over the floor), and the transept's across them:
    grey slate with a lattice of paler lozenges, and in each bay a pair of little triangular vents on each slope, the
    pairs in two staggered rows (the CMP; the 2026 photograph of the west transept, which shows about six lozenges up the
    slope)."""
    zc, zr, h = FLOOR + H['cler'], FLOOR + H['ridge'], NAVE - SKIN
    a0, a1 = FRONT + SKIN + 0.25, NORTH - SKIN - 0.25         # the roofs stop behind the gables' glass
    fr.wedge(C['slate'], [(a0, -h, zc), (a0, h, zc), (a0, 0, zr), (a1, -h, zc), (a1, h, zc), (a1, 0, zr)])
    ht = TW - SKIN
    te = TRANS - SKIN - 0.25
    fr.wedge(C['slate'], [(AC - ht, -te, zc), (AC + ht, -te, zc), (AC, -te, zr), (AC - ht, te, zc), (AC + ht, te, zc), (AC, te, zr)])
    bays = list(zip(NAVE_BAYS, NAVE_BAYS[1:])) + list(zip(CHOIR_BAYS, CHOIR_BAYS[1:]))
    for k in 'EW':
        S = Side(fr, k)
        lattice(S, C['lozenge'], h, zc, zr, TOWER[3] + 0.2, AC - TW - 0.2)        # clear of the towers and the crossing
        lattice(S, C['lozenge'], h, zc, zr, AC + TW + 0.2, a1)
        for i, (u0, u1) in enumerate(bays):
            if u1 <= NAVE_BAYS[1]: continue                     # the first bay is behind the towers
            z = FLOOR + (24.2 if i % 2 else 26.8); uc = (u0 + u1) / 2
            for du in (-0.75, 0.75): vent(S, C['slate'], C['vent'], h, zc, zr, uc + du, z)
    for k in 'NS':                                           # on the transept's slopes
        S = Side(fr, k)
        for sb in (-1, 1):
            lattice(S, C['lozenge'], ht, zc, zr, *sorted((sb * (TW + 0.2), sb * te)))
            for i, bc in enumerate((9.0, 15.4)):
                z = FLOOR + (24.2 if i % 2 else 26.8)
                for db in (-0.75, 0.75): vent(S, C['slate'], C['vent'], ht, zc, zr, sb * bc + db, z)


def cross(fr, m, a, b, z, size=1.2, along='b'):
    """A stone cross standing at (a, b, z)."""
    fr.box(m, a - 0.09, a + 0.09, b - 0.09, b + 0.09, z, z + size)
    z0, z1 = z + size * 0.55, z + max(size * 0.72, size * 0.55 + 0.18)
    if along == 'b': fr.box(m, a - 0.09, a + 0.09, b - size * 0.32, b + size * 0.32, z0, z1)
    else: fr.box(m, a - size * 0.32, a + size * 0.32, b - 0.09, b + 0.09, z0, z1)


def band(W, m, u0, u1, w0, w1, d=0.25, pitch=1.7, sink=True):
    """A string course or blind arcade across a face: a band standing out d, sunk in a row of small panels."""
    g = rect(u0, w0, u1, w1)
    if sink and w1 - w0 > 0.6:
        g = g.difference(unary_union([rect(x - 0.25, w0 + 0.18, x + 0.25, w1 - 0.18) for x in np.arange(u0 + pitch / 2, u1 - 0.2, pitch)]))
    W.relief(m, g, d, -0.0625)


def portal(W, C, c, d0, h, ws, crown, gbase, gapex, ghalf, dtop, trumeau=False, n=6, foot=FLOOR):
    """A great portal on face W about u = c: a steep gable (weathered stone) standing d0 out of the face on its jambs, with
    a roundel and a pinnacle at each foot; an arch of n orders stepping back into it; a traceried tympanum over a
    square-headed doorway (paired doors on a trumeau if asked). Returns the outer arch, to cut out of the wall behind."""
    st, lt = C['stone'], C['light']; rise = crown - ws; dl = h * 0.55 / n
    arches = [pointed(c, foot - 0.6, ws, h - k * dl, rise - k * dl, 4) for k in range(n + 1)]
    proj = Polygon([(c - ghalf, gbase), (c + ghalf, gbase), (c, gapex)]).union(rect(c - ghalf, foot - 0.6, c + ghalf, gbase + 0.01))
    W.relief(lt, proj.difference(arches[0]), d0, 0.0)
    W.relief(lt, Polygon([(c - ghalf - 0.3, gbase - 0.2), (c + ghalf + 0.3, gbase - 0.2), (c, gapex + 0.4)]).difference(
        Polygon([(c - ghalf + 0.3, gbase), (c + ghalf - 0.3, gbase), (c, gapex - 0.4)])), d0 + 0.1875, d0 - 0.5)       # its coping
    rc = (c, gbase + (gapex - gbase) * 0.42)
    W.relief(st, Point(rc).buffer(0.62, 4).difference(Point(rc).buffer(0.42, 4)), d0 + 0.125, d0 - 0.25)                 # the roundel
    W.relief(C['dark'], Point(rc).buffer(0.42, 4), d0 - 0.125, d0 - 0.375)
    for x in (c - ghalf + 0.3, c + ghalf - 0.3):             # pinnacles at the gable's feet
        W.relief(lt, rect(x - 0.3, gbase - 2.0, x + 0.3, gbase + 0.8).union(Polygon([(x - 0.3, gbase + 0.8), (x + 0.3, gbase + 0.8), (x, gbase + 2.6)])),
                 d0 + 0.3125, d0 - 0.5)
    for k in range(n):                                       # the orders, each set back behind the last
        W.relief(lt if k % 2 else st, arches[k].difference(arches[k + 1]), d0 - k * (d0 + 0.5) / n, -1.6)
    inner = arches[n]; x0, _, x1, y1 = inner.bounds
    tym = inner.intersection(rect(x0 - 1, dtop + 0.3, x1 + 1, y1 + 1))
    W.relief(C['glass'], tym, -1.125, -1.6)                  # the tympanum's tracery, glazed
    tc, tr = (c, dtop + 0.3 + (y1 - dtop - 0.3) * 0.45), min((x1 - x0) * 0.3, (y1 - dtop) * 0.3)
    tracery = [Point(tc).buffer(tr, 3).difference(Point(tc).buffer(tr - 0.16, 3)), tym.exterior.buffer(0.1, join_style=2)]
    for sx in (-1, 1):
        q = (c + sx * (x1 - x0) * 0.27, dtop + 0.3 + tr * 0.7)
        tracery.append(Point(q).buffer(tr * 0.6, 3).difference(Point(q).buffer(tr * 0.6 - 0.15, 3)))
    W.relief(st, unary_union(tracery).intersection(tym).buffer(-0.075, join_style=2).buffer(0.075, join_style=2).simplify(0.02), -0.875, -1.25)
    W.relief(st, rect(x0, dtop, x1, dtop + 0.3), -0.875, -1.6)                    # the lintel
    door = rect(x0, foot - 0.6, x1, dtop)
    if trumeau:
        W.relief(st, rect(c - 0.25, foot - 0.6, c + 0.25, dtop), -0.875, -1.6); door = door.difference(rect(c - 0.25, foot - 0.6, c + 0.25, dtop))
    W.relief(C['door'], door, -1.25, -1.6)
    return arches[0]


def small_portal(W, C, c, foot=FLOOR, d0=0.5, half=1.9):
    """A lesser doorway under its own gable: two orders and a dark door. Returns the outer arch."""
    st, lt = C['stone'], C['light']
    o = [pointed(c, foot - 0.4, foot + 2.3, 1.3 - 0.2 * k, 1.5 - 0.2 * k, 4) for k in range(3)]
    proj = Polygon([(c - half, foot + 2.5), (c + half, foot + 2.5), (c, foot + 5.6)]).union(rect(c - half, foot - 0.4, c + half, foot + 2.51))
    W.relief(lt, proj.difference(o[0]), d0, 0.0)
    W.relief(lt, Polygon([(c - half - 0.2, foot + 2.35), (c + half + 0.2, foot + 2.35), (c, foot + 5.85)]).difference(
        Polygon([(c - half + 0.25, foot + 2.5), (c + half - 0.25, foot + 2.5), (c, foot + 5.3)])), d0 + 0.125, d0 - 0.4)
    rc = (c, foot + 4.15); W.relief(st, Point(rc).buffer(0.38, 3).difference(Point(rc).buffer(0.22, 3)), d0 + 0.125, d0 - 0.2)
    for k in range(2): W.relief(st if k else lt, o[k].difference(o[k + 1]), d0 - k * 0.4, -0.75)
    W.relief(C['door'], o[2], -0.375, -0.75)
    return o[0]


# ------------------------------------------------------------------ the south front
def south_front(fr, C):
    """The CMP: "The facade is divided into three bays, reflecting the nave and aisles of the interior, separated from each
    other by full height buttresses and flanked by octagonal turrets and surmounted by stone spires. The central entrance
    features a pair of doorways flanking a moulded trumeau under a tympanum of delicate foiled design, recessed in an arched
    ensemble of six orders of mouldings and surmounted by a decorated gabled coping. Above, separated by a delicate blind
    arcade, is the southern rose window, and further above that, similarly separated by a blind arcade, is the nave gable.
    Each side bay is surmounted by spired towers, at the base of which are a secondary entrance and twin niches. In the
    intermediate storey each has a two-light window flanking the great rose window, while further above that are the pairs
    of boldly louvred and gabled arches. The towers have foiled parapets and corner gargoyles." Heights are the south
    elevation's (RL = 29.1 + its pixels / 19.9 over the top of the steps)."""
    W = fr.face('S', FRONT); st, lt, dk = C['stone'], C['light'], C['dark']
    tb0, tb1, ta0, ta1 = TOWER; ztop = 65.5                  # the towers' cornice
    # the central bay: portal, arcade, rose, arcade, gable
    zg0, zg1 = FLOOR + 22.6, FLOOR + 30.9                  # the gable as steep as the roof behind it, its foot behind the gallery
    outline = rect(-tb0, FOUND, tb0, zg0).union(Polygon([(-tb0, zg0 - 0.01), (tb0, zg0 - 0.01), (0, zg1)]))
    rose_c, rose_r = 47.9, 3.6
    rose_h = Point(0, rose_c).buffer(rose_r, 6)
    gw = pointed(0, FLOOR + 25.2, FLOOR + 27.0, 0.9, 1.4)
    arch = portal(W, C, 0.0, 1.0, 3.2, FLOOR + 6.0, FLOOR + 10.0, FLOOR + 7.0, FLOOR + 14.0, 4.65, FLOOR + 4.4, trumeau=True, foot=PODIUM)
    W.relief(st, outline.difference(unary_union([rose_h, gw, arch])), 0.0, -SKIN)
    W.relief(C['glass'], rose_h.buffer(0.06), -0.5, -SKIN - 0.125); rose(W, lt, 0, rose_c, rose_r, 16)
    W.relief(C['glass'], gw.buffer(0.06, join_style=2), -0.5, -SKIN - 0.125); mullions(W, lt, gw, 3, head=True)
    cross(fr, lt, FRONT - 0.5, 0, FLOOR + 14.0, 1.0)
    band(W, lt, -AISLE, AISLE, 41.7, 42.7)                   # the blind arcade under the rose, across the whole front
    band(W, lt, -AISLE, AISLE, 52.0, 53.5)                   # and the gallery over it
    band(W, lt, -AISLE, AISLE, FLOOR + 1.0, FLOOR + 1.3, 0.25, sink=False)
    W.relief(lt, Polygon([(-tb0 - 0.2, zg0 - 0.2), (tb0 + 0.2, zg0 - 0.2), (0, zg1 + 0.3)]).difference(
        Polygon([(-tb0 + 0.5, zg0), (tb0 - 0.5, zg0), (0, zg1 - 0.5)])), 0.25, -1.0)          # the gable's raking coping
    cross(fr, lt, FRONT + 0.2, 0, zg1 + 0.2, 1.6)
    # the towers: a side portal with twin niches, a two-light window, the louvred belfry under gables, the cornice
    for s in (-1, 1):
        bc = s * (tb0 + tb1) / 2; lo, hi = sorted((s * tb0, s * tb1))
        fr.box(st, ta0 + SKIN, ta1 - SKIN, s * (tb0 + SKIN), s * (tb1 - SKIN), FOUND, ztop)        # its core
        win = pointed(bc, FLOOR + 16.0, FLOOR + 18.9, 1.25, 1.7)
        bel = [pointed(bc + x, FLOOR + 24.1, FLOOR + 28.9, 0.8, 1.6) for x in (-1.5, 1.5)]
        door = small_portal(W, C, bc, foot=PODIUM, d0=0.5, half=1.95)
        skin(W, st, C['glass'], rect(lo, FOUND, hi, ztop).difference(door), [win], [(h, C['louvre']) for h in bel])
        mould(W, lt, [win] + bel); mullions(W, lt, win, 2, head=True)
        for h in bel: mullions(W, lt, h, 2)
        for x in (-1, 1):                                    # the twin niches beside the portal
            W.relief(dk, pointed(bc + x * 2.3, FLOOR + 1.6, FLOOR + 4.6, 0.35, 0.6), -0.125, -0.4)
        for x in (-1.5, 1.5):                                # gables over the belfry openings
            gable_relief(W, lt, bc + x, FLOOR + 30.0, 1.45, FLOOR + 34.9, 0.375, -0.0625, cut=bel[0 if x < 0 else 1].buffer(0.2))
        # the tower's other faces: the outer side (to College Street or the east), and the north face over the aisle
        sd, sg = fr.face('W' if s < 0 else 'E', s * tb1), (-1 if s < 0 else 1)
        ac = (ta0 + ta1) / 2
        win2 = pointed(sg * ac, FLOOR + 16.0, FLOOR + 18.9, 1.25, 1.7)
        bel2 = [pointed(sg * (ac + x), FLOOR + 24.1, FLOOR + 28.9, 0.8, 1.6) for x in (-1.5, 1.5)]
        skin(sd, st, C['glass'], rect(min(sg * ta0, sg * ta1), FOUND, max(sg * ta0, sg * ta1), ztop), [win2], [(h, C['louvre']) for h in bel2])
        mould(sd, lt, [win2]); mullions(sd, lt, win2, 2)
        for h in bel2: mullions(sd, lt, h, 2)
        for x in (-1.5, 1.5): gable_relief(sd, lt, sg * (ac + x), FLOOR + 30.0, 1.45, FLOOR + 34.9, 0.375, -0.0625)
        band(sd, lt, min(sg * ta0, sg * ta1), max(sg * ta0, sg * ta1), 41.7, 42.7)
        band(sd, lt, min(sg * ta0, sg * ta1), max(sg * ta0, sg * ta1), 52.0, 53.5)
        nf = fr.face('N', ta1)                               # u = -b
        bel3 = [pointed(-(bc + x), FLOOR + 24.1, FLOOR + 28.9, 0.8, 1.6) for x in (-1.5, 1.5)]
        skin(nf, st, C['glass'], rect(min(-lo, -hi), FLOOR + 13.0, max(-lo, -hi), ztop), [], [(h, C['louvre']) for h in bel3])
        for x in (-1.5, 1.5): gable_relief(nf, lt, -(bc + x), FLOOR + 30.0, 1.45, FLOOR + 34.9, 0.375, -0.0625)
        # cornice, foiled parapet and corner pinnacles
        fr.box(lt, ta0 - 0.3, ta1 + 0.3, s * (tb0 - 0.3), s * (tb1 + 0.3), ztop, ztop + 0.45)
        par = [(ta0 - 0.15, ta1 + 0.15, s * (tb0 - 0.15), s * (tb0 + 0.3)), (ta0 - 0.15, ta1 + 0.15, s * (tb1 - 0.3), s * (tb1 + 0.15)),
               (ta0 - 0.15, ta0 + 0.3, s * tb0, s * tb1), (ta1 - 0.3, ta1 + 0.15, s * tb0, s * tb1)]
        for a0, a1, b0, b1 in par: fr.box(st, a0, a1, b0, b1, ztop + 0.45, ztop + 1.5)
        for a in (ta0, ta1):
            for b in (tb0, tb1): pinnacle(fr, lt, a, s * b, ztop, 74.1, 0.55, n=8, shaft=0.45)
        # the full-height buttresses either side of the tower's front, in three stages
        for b in (tb0, tb1 - 0.4):
            for d, z in ((1.3, FLOOR + 12.0), (0.9, FLOOR + 24.0), (0.5, ztop - 1.0)):
                fr.box(st, FRONT - d, FRONT + 0.1, s * (b - 0.45), s * (b + 0.45), FOUND, z)
        spire(fr, C, SPIRE[0], s * SPIRE[1])
        turret(fr, C, TURRET[0], s * TURRET[1])


def turret(fr, C, a, b):
    """An octagonal turret at the front's outer corner, banded, ending in a pinnacle (RL 57.5 and 63.5, the elevation)."""
    fr.prism(C['stone'], octagon(a, b, TURRET[2]), FOUND, 57.5)
    for z in (41.7, 52.0): fr.prism(C['light'], octagon(a, b, TURRET[2] + 0.2), z, z + 0.5)
    fr.prism(C['light'], octagon(a, b, TURRET[2] + 0.25), 57.5, 58.0)
    fr.prism(C['stone'], octagon(a, b, TURRET[2] - 0.15), 58.0, 63.5, taper=0.0, about=(a, b))


def spire(fr, C, a, b):
    """The spire: an octagon 5.2 m across its flats where it leaves the tower (3.75 m at RL 74 in the south elevation, 58
    per cent of the tower's width in the photograph from the square; the CMP's 6 m is the steel frame at its widest, the
    lucarnes' level), rising to its cross at SPIRE_TIP; two bands; lucarnes on its four cardinal faces at its foot and smaller ones a
    third of the way up (the photographs)."""
    m, lt = C['spire'], C['light']; z0, hw = SPIRE[3], SPIRE[2]; zt = SPIRE_TIP - 1.3
    r = lambda z: hw * (zt - z) / (zt - z0)
    fr.prism(m, octagon(a, b, hw), z0 - 0.375, z0)
    fr.prism(m, octagon(a, b, hw), z0, zt, taper=0.0, about=(a, b))
    for z in (76.5, 86.5): fr.prism(m, octagon(a, b, r(z) + 0.18), z, z + 0.45, taper=(r(z + 0.45) + 0.18) / (r(z) + 0.18), about=(a, b))
    for zl, w, hh in ((68.4, 0.85, 3.6), (79.5, 0.5, 2.2)):
        for k in range(4):
            e = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)]); q = np.array([-e[1], e[0]])
            out, back = r(zl) + 0.3, r(zl + hh) - 0.6
            def P(d, x, z): return (a + e[0] * d + q[0] * x, b + e[1] * d + q[1] * x, z)
            front = [P(out, -w, zl), P(out, w, zl), P(out, w, zl + hh * 0.6), P(out, 0, zl + hh), P(out, -w, zl + hh * 0.6)]
            prism_solid(fr, m, front, [P(back, x, z) for (_, _, z), x in zip(front, (-w, w, w, 0, -w))])
            sl = [P(out + 0.12, -w * 0.45, zl + 0.25), P(out + 0.12, w * 0.45, zl + 0.25), P(out + 0.12, w * 0.45, zl + hh * 0.5), P(out + 0.12, -w * 0.45, zl + hh * 0.5)]
            prism_solid(fr, C['louvre'], sl, [P(out - 0.2, x, z) for (_, _, z), x in zip(sl, (-w * 0.45, w * 0.45, w * 0.45, -w * 0.45))])
    cross(fr, lt, a, b, zt - 0.1, 1.4)


# ------------------------------------------------------------------ the transept fronts
def transept_fronts(fr, C):
    """The CMP: "On each side the transept thrusts forward, flanked by high pinnacled turrets, stepped buttresses, and lower,
    parapeted transept aisles. The transept fenestration echoes the design of the south nave facade, with a gabled entrance
    doorway, a large rose window above, and a traceried window in the parapeted gable above that." Composed after the 2026
    photograph of the west front taken square on from College Street, scaled from the 11.5 m width of the transept (31 px/m
    at the front, to about 0.3 m): the gabled bay 8.4 m wide between square turrets 2.6 m across that step back twice and
    turn octagonal under their pinnacles; the portal's gable 9 m wide, its apex 11.9 m up, the arch's crown 8.2, the door's
    head 3.9; strings at 12.9 and 22.4; the rose's centre at 17.4, 3.1 m in radius; the three-light gable window 22.9 to
    27.3; a lesser gabled doorway under a three-light window in each flanking bay; a broad flight of steps across all three
    bays with lamp piers at its foot, and the bronze statue of St Mary MacKillop before the north doorway (west front only)."""
    st, lt = C['stone'], C['light']
    for sb in (-1, 1):
        W, su = (fr.face('W', -TRANS), -1) if sb < 0 else (fr.face('E', TRANS), 1); c = su * AC
        zg0, zg1 = FLOOR + 23.0, FLOOR + 30.9
        outline = rect(c - TW, FOUND, c + TW, zg0).union(Polygon([(c - TW, zg0 - 0.01), (c + TW, zg0 - 0.01), (c, zg1)]))
        rose_c, rose_r = FLOOR + 17.4, 3.1
        rose_h = Point(c, rose_c).buffer(rose_r, 8)
        gw = pointed(c, FLOOR + 22.5, FLOOR + 25.6, 1.75, 2.7, 5)     # about 40 per cent of the wall between the turrets
        arch = portal(W, C, c, 1.25, 3.0, FLOOR + 4.6, FLOOR + 8.2, FLOOR + 5.2, FLOOR + 11.9, 4.4, FLOOR + 3.9)
        W.relief(st, outline.difference(unary_union([arch, rose_h, gw])), 0.0, -SKIN)
        W.relief(C['glass'], rose_h.buffer(0.06), -0.5, -SKIN - 0.125); rose(W, lt, c, rose_c, rose_r, 8)
        W.relief(C['glass'], gw.buffer(0.06, join_style=2), -0.5, -SKIN - 0.125); mullions(W, lt, gw, 3, head='full'); mould(W, lt, [gw], 0.42, 0.3125)
        cross(fr, lt, AC, sb * (TRANS + 1.25), FLOOR + 11.9, 1.4, along='a')
        band(W, lt, c - TW, c + TW, FLOOR + 12.7, FLOOR + 13.1, 0.25, sink=False)
        band(W, lt, c - TW, c + TW, FLOOR + 21.8, FLOOR + 22.2, 0.25, sink=False)
        W.relief(lt, Polygon([(c - TW - 0.2, zg0 - 0.2), (c + TW + 0.2, zg0 - 0.2), (c, zg1 + 0.3)]).difference(
            Polygon([(c - TW + 0.5, zg0), (c + TW - 0.5, zg0), (c, zg1 - 0.5)])), 0.25, -1.0)
        cross(fr, lt, AC, sb * (TRANS + 0.1), zg1 + 0.2, 1.5, along='a')
        for s in (-1, 1): stepped_turret(fr, C, AC + s * 5.9, sb * (TRANS + 0.5), sb)
        # the transept aisles' ends either side, and on the west the chapels to the north: windows, battlements
        runs = [(54.0, AC - 6.8), (AC + 6.8, 76.7)] + ([(76.7, 88.5)] if sb < 0 else [])
        for r0, r1 in runs:
            lo, hi = sorted((su * r0, su * r1)); n = max(1, int(round((r1 - r0) / 5.9))); chapel = r0 >= 76.7
            us = [su * (r0 + (k + 0.5) * (r1 - r0) / n) for k in range(n)]
            ws = [pointed(u, FLOOR + (4.4 if chapel else 5.7), FLOOR + (8.0 if chapel else 9.0), 1.45, 2.1, 5) for u in us]
            doors = [] if chapel else [small_portal(W, C, us[0])]
            skin(W, st, C['glass'], rect(lo, FOUND, hi, FLOOR + H['aisle']).difference(unary_union(doors)) if doors else rect(lo, FOUND, hi, FLOOR + H['aisle']), ws)
            mould(W, lt, ws)
            for h in ws: mullions(W, lt, h, 3, head='full' if not chapel else True)
            W.relief(C['dark'], rect(lo - 0.05, FOUND, hi + 0.05, FLOOR - 0.3).union(rect(lo - 0.05, FOUND, hi + 0.05, FLOOR + H['plinth']) if chapel else rect(lo, FOUND, lo + 0.01, FOUND + 0.01)), 0.25, -0.5)
            W.relief(lt, rect(lo - 0.1, FLOOR + H['aisle'], hi + 0.1, FLOOR + H['aisle'] + 0.3), 0.25, -SKIN)
            W.relief(st, rect(lo, FLOOR + H['aisle'] + 0.3, hi, FLOOR + H['aisle_par']), 0.125, -0.5)
            m = max(1, int(round((hi - lo) / 1.1)))
            for k in range(m):
                x = lo + (k + 0.5) * (hi - lo) / m; W.relief(st, rect(x - 0.3, FLOOR + H['aisle_par'], x + 0.3, FLOOR + H['merlon']), 0.125, -0.5)
            for u in ((r0,) if not chapel and r1 <= AC else (r1,) if not chapel else (r0, r1)):     # stepped buttresses
                buttress(fr, C, u, sb * TRANS, sb)
            if chapel: fr.box(C['metal'], r0 + 0.1, r1 - 0.1, sb * (AISLE + 0.3), sb * (TRANS - 0.45), FLOOR + H['aisle'] - 0.3, FLOOR + H['aisle'] + 0.15)
        transept_steps(fr, C, sb)
    # the west chapels' north end, a window under battlements
    N = fr.face('N', 88.5); h = pointed(15.65, FLOOR + 4.6, FLOOR + 8.6, 1.2, 1.7)    # u = -b
    skin(N, st, C['glass'], rect(AISLE, FOUND, TRANS, FLOOR + H['aisle']), [h]); mould(N, lt, [h]); mullions(N, lt, h, 2)
    N.relief(lt, rect(AISLE - 0.1, FLOOR + H['aisle'], TRANS + 0.1, FLOOR + H['aisle'] + 0.3), 0.25, -SKIN)
    N.relief(st, rect(AISLE, FLOOR + H['aisle'] + 0.3, TRANS, FLOOR + H['aisle_par']), 0.125, -0.5)
    for x in np.linspace(AISLE + 0.6, TRANS - 0.6, 6): N.relief(st, rect(x - 0.3, FLOOR + H['aisle_par'], x + 0.3, FLOOR + H['merlon']), 0.125, -0.5)


def stepped_turret(fr, C, a, b, sb):
    """A turret at the corner of a transept front (the 2026 photograph, where each is about a fifth of the front's width and
    the gabled wall between them about three turret-widths): a square shaft 3.2 m across standing 2.1 m out of the front,
    set back twice under bold pale weathered offsets with gablets on its three open faces, then an octagonal stage and a
    crocketed pinnacle rising above the gable's apex (37 m over the floor)."""
    st, lt = C['stone'], C['light']
    stages = [(1.6, FOUND, FLOOR + 12.9), (1.38, FLOOR + 13.7, FLOOR + 21.4), (1.18, FLOOR + 22.2, FLOOR + 26.4)]
    dirs = [np.array([0.0, float(sb)]), np.array([1.0, 0.0]), np.array([-1.0, 0.0])]       # its front and two sides, (a, b)
    for k, (hw, z0, z1) in enumerate(stages):
        fr.box(st, a - hw, a + hw, b - hw, b + hw, z0 if k == 0 else z0 - 0.9, z1)
        nxt = stages[k + 1][0] if k + 1 < len(stages) else 1.0
        sq = [(a - hw - 0.12, b - hw - 0.12), (a + hw + 0.12, b - hw - 0.12), (a + hw + 0.12, b + hw + 0.12), (a - hw - 0.12, b + hw + 0.12)]
        fr.prism(lt, sq, z1, z1 + 0.8, taper=(nxt + 0.02) / (hw + 0.12), about=(a, b))           # the weathered offset, pale
        for e in dirs:                                       # a gablet on each open face of the stage above
            q = np.array([-e[1], e[0]]); w = nxt * 0.75
            P = lambda d, x, z: (a + e[0] * d + q[0] * x, b + e[1] * d + q[1] * x, z)
            prism_solid(fr, lt, [P(nxt + 0.12, -w, z1 + 0.6), P(nxt + 0.12, w, z1 + 0.6), P(nxt + 0.12, 0, z1 + 2.4)],
                        [P(nxt - 0.6, -w, z1 + 0.6), P(nxt - 0.6, w, z1 + 0.6), P(nxt - 0.6, 0, z1 + 2.4)])
    zo = FLOOR + 27.2
    fr.prism(st, octagon(a, b, 1.15), zo - 0.1, FLOOR + 31.0)
    fr.prism(lt, octagon(a, b, 1.32), FLOOR + 31.0, FLOOR + 31.4)
    fr.prism(lt, octagon(a, b, 1.05), FLOOR + 31.4, FLOOR + 37.0, taper=0.0, about=(a, b))
    for z in (FLOOR + 32.8, FLOOR + 34.4):                    # crocket rings
        r = 1.05 * (FLOOR + 37.0 - z) / 5.6 + 0.15; fr.prism(lt, octagon(a, b, r), z, z + 0.3)
    for k in range(4):                                        # gablets round the octagonal stage
        e = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)]); q = np.array([-e[1], e[0]])
        P = lambda d, x, z: (a + e[0] * d + q[0] * x, b + e[1] * d + q[1] * x, z)
        prism_solid(fr, lt, [P(1.27, -0.55, FLOOR + 29.4), P(1.27, 0.55, FLOOR + 29.4), P(1.27, 0, FLOOR + 31.6)],
                    [P(0.5, -0.55, FLOOR + 29.4), P(0.5, 0.55, FLOOR + 29.4), P(0.5, 0, FLOOR + 31.6)])


def buttress(fr, C, a, b, sb):
    """A stepped buttress on a front (b = const) at a: three stages under weathered offsets, each with a little gable."""
    st, lt = C['stone'], C['light']
    for d, z0, z1, hw in ((1.4, FOUND, FLOOR + 6.0, 0.5), (0.95, FOUND, FLOOR + 11.0, 0.45), (0.55, FOUND, FLOOR + 14.8, 0.4)):
        fr.box(st, a - hw, a + hw, b - sb * 0.1, b + sb * d, z0, z1)
        fr.wedge(lt, [(a - hw - 0.05, b + sb * (d + 0.05), z1), (a + hw + 0.05, b + sb * (d + 0.05), z1), (a, b + sb * (d + 0.05), z1 + 0.9),
                      (a - hw - 0.05, b - sb * 0.05, z1), (a + hw + 0.05, b - sb * 0.05, z1), (a, b - sb * 0.05, z1 + 0.9)])


def transept_steps(fr, C, sb):
    """The broad flight across a transept front and its flanking bays, from the floor down to the footpath (about 1.1 m:
    the elevation model gives 28.3 to 28.9 at its foot), with stone piers carrying lamps at its foot; on College Street the
    bronze statue of St Mary of the Cross before the north doorway, and the low fence along the footpath either side."""
    dk, st, lt = C['dark'], C['stone'], C['light']
    foot = 28.3; n = 7; b0 = sb * (TRANS + 1.6)
    fr.box(dk, 53.5, 77.0, sb * TRANS, b0, FOUND, FLOOR - 0.05)                               # the landing
    for k in range(n):
        z = FLOOR - 0.05 - (k + 1) * (FLOOR - 0.05 - foot) / n
        fr.box(dk, 53.5, 77.0, b0 + sb * k * 0.36, b0 + sb * (k + 1) * 0.36, FOUND, z)
    bf = b0 + sb * n * 0.36
    for a in (53.9, AC - 4.0, AC + 4.0, 76.6):               # the lamp piers and their lanterns
        fr.box(st, a - 0.45, a + 0.45, bf - sb * 0.9, bf, FOUND, foot + 1.5)
        fr.box(lt, a - 0.55, a + 0.55, bf - sb * 1.0, bf + sb * 0.1, foot + 1.5, foot + 1.75)
        fr.box(C['iron'], a - 0.08, a + 0.08, bf - sb * 0.53, bf - sb * 0.37, foot + 1.75, foot + 2.9)
        fr.box(C['lamp'], a - 0.22, a + 0.22, bf - sb * 0.67, bf - sb * 0.23, foot + 2.9, foot + 3.5)
        fr.prism(C['iron'], octagon(a, bf - sb * 0.45, 0.3), foot + 3.5, foot + 3.9, taper=0.0, about=(a, bf - sb * 0.45))
    if sb < 0:
        a = AC + 8.6                                          # St Mary MacKillop, on a low plinth before the north doorway
        fr.box(st, a - 0.9, a + 0.9, sb * (TRANS + 2.0), sb * (TRANS + 3.4), FOUND, FLOOR + 0.2)
        fr.prism(C['bronze'], octagon(a, sb * (TRANS + 2.7), 0.45), FLOOR + 0.2, FLOOR + 1.9, taper=0.6, about=(a, sb * (TRANS + 2.7)))
        fr.prism(C['bronze'], octagon(a, sb * (TRANS + 2.7), 0.2), FLOOR + 1.9, FLOOR + 2.3)
        for r0, r1 in ((12.0, 53.5), (77.0, 107.0)):          # the fence on its kerb, either side of the steps
            fr.box(st, r0, r1, sb * (bf - 0.25 * sb * sb), sb * (abs(bf) + 0.25), FOUND, foot + 0.45)
            fr.box(C['iron'], r0, r1, sb * (abs(bf) - 0.08), sb * (abs(bf) + 0.08), foot + 1.45, foot + 1.6)
            for x in np.arange(r0 + 0.4, r1, 1.25):
                fr.box(C['iron'], x - 0.08, x + 0.08, sb * (abs(bf) - 0.08), sb * (abs(bf) + 0.08), foot + 0.45, foot + 1.75)
            for x in np.arange(r0, r1 + 0.1, 6.0):
                fr.box(st, x - 0.3, x + 0.3, sb * (abs(bf) - 0.3), sb * (abs(bf) + 0.3), foot + 0.45, foot + 1.9)


# ------------------------------------------------------------------ the crossing tower
def crossing_tower(fr, C):
    """The CMP: "The tower is square, with slender corner turrets having elaborately crocketed pinnacles, a foiled parapet
    frieze, and pairs of gabled and stone-louvred belfry openings, between which are secondary pinnacles." The north
    elevation: openings 2.9 m wide, 32.1 to 37.0 m over the floor; the parapet's top at 39.8; the corner pinnacles to 46."""
    st, lt = C['stone'], C['light']; z0, zt, zp = FLOOR + 21.0, FLOOR + H['tower'], FLOOR + H['tower_par']
    fr.box(st, AC - TW + SKIN, AC + TW - SKIN, -(TW - SKIN), TW - SKIN, z0, zt)
    for side in 'SNWE':
        at = {'S': AC - TW, 'N': AC + TW, 'W': -TW, 'E': TW}[side]; W = fr.face(side, at)
        c = {'S': 0.0, 'N': 0.0, 'W': -AC, 'E': AC}[side]
        bel = [pointed(c + x, FLOOR + 32.1, FLOOR + 35.2, 1.25, 1.8) for x in (-2.3, 2.3)]
        skin(W, st, C['glass'], rect(c - TW, z0, c + TW, zt), [], [(h, C['louvre']) for h in bel])
        mould(W, lt, bel)
        for h in bel: mullions(W, lt, h, 2, head=False)
        for x in (-2.3, 2.3): gable_relief(W, lt, c + x, FLOOR + 34.8, 1.85, zp - 0.1, 0.375, -0.0625, cut=bel[0 if x < 0 else 1].buffer(0.2))
        band(W, lt, c - TW, c + TW, FLOOR + 31.0, FLOOR + 31.35, 0.25, sink=False)
        W.relief(lt, rect(c - TW - 0.3, zt - 0.3, c + TW + 0.3, zt), 0.375, -0.5)                # the cornice
        W.relief(st, rect(c - TW, zt, c + TW, zp).difference(unary_union([Point(x, zt + 0.5).buffer(0.3, 1) for x in np.arange(c - TW + 0.8, c + TW - 0.5, 1.3)])),
                 0.125, -0.5)                                                                   # the foiled parapet
    fr.box(C['lead'], AC - TW + 0.6, AC + TW - 0.6, -(TW - 0.6), TW - 0.6, zt, zt + 0.15)
    for a in (AC - TW, AC + TW):                             # the corner turrets and their crocketed pinnacles
        for b in (-TW, TW):
            fr.prism(st, octagon(a, b, 0.8), z0, FLOOR + 40.4)
            fr.prism(lt, octagon(a, b, 0.95), FLOOR + 40.4, FLOOR + 40.8)
            fr.prism(lt, octagon(a, b, 0.75), FLOOR + 40.8, FLOOR + H['cross_pin'], taper=0.0, about=(a, b))
            for z in (FLOOR + 42.2, FLOOR + 43.6):           # crocket rings, so the pinnacle reads stepped against the sky
                r = 0.75 * (FLOOR + H['cross_pin'] - z) / (H['cross_pin'] - 40.8) + 0.15
                fr.prism(lt, octagon(a, b, r), z, z + 0.3)
    for a, b in ((AC - TW, 0), (AC + TW, 0), (AC, -TW), (AC, TW)):      # the secondary pinnacles between the openings
        pinnacle(fr, lt, a, b, FLOOR + 36.0, FLOOR + 43.6, 0.28, shaft=0.5)


# ------------------------------------------------------------------ the north end
def north_end(fr, C):
    """The CMP: "A major central parapeted gable again marks the end of the sanctuary volume, but the aisles are here
    terminated by secondary parapeted gables. The facade is dominated by the great north window, of eight lights with multi
    foiled tracery in the arch above and a blind arcade at sill level. On each side are stepped wall buttresses, the deepest
    and most substantial of the whole Cathedral." Heights from the north elevation."""
    st, lt = C['stone'], C['light']; N = fr.face('N', NORTH)          # u = -b
    zg0, zg1 = FLOOR + 22.6, FLOOR + 30.9; hb = 5.6
    outline = rect(-hb, FOUND, hb, zg0).union(Polygon([(-hb, zg0 - 0.01), (hb, zg0 - 0.01), (0, zg1)]))
    win = pointed(0, FLOOR + 5.9, FLOOR + 15.5, 3.75, 5.3, 8)
    gw = pointed(0, FLOOR + 24.0, FLOOR + 26.6, 1.4, 2.0)
    skin(N, st, C['glass'], outline, [win, gw]); mould(N, lt, [win, gw], 0.3)
    mullions(N, lt, gw, 3)
    x0, y0, x1, y1 = win.bounds; bars = [rect(x0 + k * 0.9375 - 0.1, y0, x0 + k * 0.9375 + 0.1, FLOOR + 15.5) for k in range(1, 8)]
    head = [Point(0, FLOOR + 18.0).buffer(1.5, 16).difference(Point(0, FLOOR + 18.0).buffer(1.3, 16)), rect(x0, FLOOR + 15.4, x1, FLOOR + 15.6)]
    for s in (-1, 1):
        head.append(pointed(s * 1.875, FLOOR + 15.5, FLOOR + 15.5, 1.875, 2.6, 6).exterior.buffer(0.1))
    N.relief(lt, unary_union(bars + head).intersection(win), -0.125, -0.375)
    band(N, lt, -3.75, 3.75, FLOOR + 4.8, FLOOR + 5.7)                     # the blind arcade at sill level
    N.relief(lt, Polygon([(-hb - 0.2, zg0 - 0.2), (hb + 0.2, zg0 - 0.2), (0, zg1 + 0.3)]).difference(
        Polygon([(-hb + 0.5, zg0), (hb - 0.5, zg0), (0, zg1 - 0.5)])), 0.25, -1.0)
    for x in (-2.6, -1.3, 0.0, 1.3, 2.6):                                  # the five niches in the gable, with their figures
        z = FLOOR + (28.3 if x == 0 else 23.0)
        if x != 0: N.relief(C['dark'], pointed(x * 1.0, z, z + 1.1, 0.32, 0.5), -0.125, -0.5)
    cross(fr, lt, NORTH - 0.2, 0, zg1 + 0.2, 1.6)
    # the aisles' ends and their gables
    for s in (-1, 1):
        lo, hi = sorted((-s * 7.0, -s * AISLE)); c = -s * 9.6
        h = pointed(c, FLOOR + 4.8, FLOOR + 8.8, 1.2, 1.9)
        ring = Point(c, FLOOR + 15.2).buffer(0.8, 12)
        out = rect(lo, FOUND, hi, FLOOR + 13.0).union(Polygon([(lo, FLOOR + 12.99), (hi, FLOOR + 12.99), (c, FLOOR + 18.8)]))
        skin(N, st, C['glass'], out, [h, ring]); mould(N, lt, [h]); mullions(N, lt, h, 2)
        N.relief(lt, Polygon([(lo - 0.2, FLOOR + 12.8), (hi + 0.2, FLOOR + 12.8), (c, FLOOR + 19.1)]).difference(
            Polygon([(lo + 0.4, FLOOR + 13.0), (hi - 0.4, FLOOR + 13.0), (c, FLOOR + 18.6)])), 0.25, -1.0)
        cross(fr, lt, NORTH - 0.2, s * 9.6, FLOOR + 18.9, 1.0)
        fr.box(st, NORTH - 5.0, NORTH - SKIN, s * 7.0, s * 11.0, FLOOR + 12.0, FLOOR + 17.5)      # behind the aisle's gable
        fr.wedge(C['slate'], [(NORTH - 5.0, s * 7.0, FLOOR + 13.0), (NORTH - 5.0, s * AISLE, FLOOR + 13.0), (NORTH - 5.0, s * 9.6, FLOOR + 18.3),
                              (NORTH - 0.4, s * 7.0, FLOOR + 13.0), (NORTH - 0.4, s * AISLE, FLOOR + 13.0), (NORTH - 0.4, s * 9.6, FLOOR + 18.3)])
        # the deep stepped buttresses either side of the great window, and lesser ones at the aisles' corners
        for d, z in ((1.9, FLOOR + 8.0), (1.3, FLOOR + 16.0), (0.7, FLOOR + 22.8)):
            fr.box(st, NORTH - 0.1, NORTH + d, s * 5.4, s * 7.0, FOUND, z)
        fr.box(C['light'], NORTH - 0.1, NORTH + 2.1, s * 5.3, s * 7.1, FLOOR + 7.6, FLOOR + 8.0)
        fr.prism(st, octagon(NORTH + 0.35, s * 6.2, 0.75), FLOOR + 21.0, FLOOR + 25.0)          # the buttress ends in an octagonal
        fr.prism(lt, octagon(NORTH + 0.35, s * 6.2, 0.9), FLOOR + 25.0, FLOOR + 25.4)           # turret and a tall pinnacle, its
        pinnacle(fr, lt, NORTH + 0.35, s * 6.2, FLOOR + 25.4, FLOOR + 31.6, 0.65, n=8, shaft=0.3)  # tip level with the gable's cross
        for d, z in ((1.2, FLOOR + 7.0), (0.7, FLOOR + 12.6)):
            fr.box(st, NORTH - 0.1, NORTH + d, s * (AISLE - 0.9), s * (AISLE + 0.1), FOUND, z)
        pinnacle(fr, lt, NORTH + 0.3, s * (AISLE - 0.4), FLOOR + 12.6, FLOOR + 18.0, 0.45, shaft=0.4)
    N.relief(C['dark'], rect(-AISLE - 0.05, FOUND, AISLE + 0.05, FLOOR + H['plinth']), 0.25, -0.5)


# ------------------------------------------------------------------ the sacristy, the porches and the east promenade
SACRISTY = [(76.5, 12.2), (76.5, 32.8), (104.8, 32.8), (107.0, 30.35), (107.0, 27.2), (105.3, 25.4), (107.1, 23.6), (107.1, 20.5),
            (104.8, 18.4), (96.2, 18.4), (96.2, 12.2)]            # OSM way 16749128's north-east part, in (a, b)


def annexes(fr, C):
    """The sacristy suite (the CMP: "a large Sacristy consisting of a double-gabled pitched slate roof above dressed stone
    walls. The roof is hipped over the northern end which has hexagonal shaped bays"; "its faceted twin northern bays pierced
    by two-light pointed arched windows"): walls 5.9 m and ridges 12 m over the floor (the north elevation). The porches on
    either side of the nave's third bay, from OSM and the side elevations. The promenade along the east side over the arcade
    to the crypt (the east elevation; its width an estimate)."""
    st, lt, sl = C['stone'], C['light'], C['slate']; ze, zr = FLOOR + 5.9, FLOOR + 12.0
    fr.prism(st, SACRISTY, FOUND, ze - 0.3)
    fr.prism(lt, [(a, b) for a, b in Polygon(SACRISTY).buffer(0.15, join_style=2).exterior.coords[:-1]], ze - 0.3, ze)
    E = fr.face('E', 32.8)
    for a in (80.5, 86.0, 91.5, 97.0, 102.0):
        h = pointed(a, FLOOR + 1.2, FLOOR + 3.4, 0.75, 1.0)
        E.relief(C['glass'], h, 0.125, -0.125); E.relief(lt, h.buffer(0.18, join_style=2).difference(h), 0.25, -0.125)
    for (a0, b0), (a1, b1) in zip(SACRISTY[2:9], SACRISTY[3:10]):          # the faceted bays' windows
        if math.hypot(a1 - a0, b1 - b0) < 2.0: continue
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2; t = np.array([a1 - a0, b1 - b0]) / math.hypot(a1 - a0, b1 - b0); n = np.array([t[1], -t[0]])
        q = lambda x, z, d: (am + t[0] * x + n[0] * d, bm + t[1] * x + n[1] * d, z)
        f = [q(-0.6, FLOOR + 1.2, 0.12), q(0.6, FLOOR + 1.2, 0.12), q(0.6, FLOOR + 3.4, 0.12), q(0, FLOOR + 4.2, 0.12), q(-0.6, FLOOR + 3.4, 0.12)]
        prism_solid(fr, C['glass'], f, [q(x, z, -0.2) for x, z in ((-0.6, FLOOR + 1.2), (0.6, FLOOR + 1.2), (0.6, FLOOR + 3.4), (0, FLOOR + 4.2), (-0.6, FLOOR + 3.4))])
    for b0, b1 in ((18.4, 25.6), (25.6, 32.8)):              # the twin roofs, gabled to the south, hipped over the bays
        bc = (b0 + b1) / 2; ah = 101.2
        fr.wedge(sl, [(76.5, b0 - 0.3, ze), (76.5, b1 + 0.3, ze), (76.5, bc, zr), (ah, b0 - 0.3, ze), (ah, b1 + 0.3, ze), (ah, bc, zr)])
        ring = [(ah, b0 - 0.3), (104.9, b0 - 0.3)] + [(a + 0.25, b) for a, b in SACRISTY[2:9] if b0 - 0.01 <= b <= b1 + 0.01 and a > 104] + [(104.9, b1 + 0.3), (ah, b1 + 0.3)]
        ring = sorted(set(ring), key=lambda q: math.atan2(q[1] - bc, q[0] - 103.5))
        fr.prism(sl, ring, ze, zr, taper=0.0, about=(ah, bc))
    # the link along the choir aisle, under a lean-to against it
    fr.wedge(sl, [(76.5, AISLE - 0.3, FLOOR + 10.2), (76.5, 18.4, ze), (76.5, AISLE - 0.3, ze), (96.2, AISLE - 0.3, FLOOR + 10.2), (96.2, 18.4, ze), (96.2, AISLE - 0.3, ze)])
    # the west porch, gabled toward College Street
    a0, a1, bw = 23.3, 30.9, -TRANS; ac = (a0 + a1) / 2; ze2 = FLOOR + 8.5
    fr.box(st, a0, a1, -AISLE, bw, FOUND, ze2)
    W = fr.face('W', bw); door = pointed(-ac, FLOOR, FLOOR + 3.4, 1.1, 1.6)
    W.relief(C['door'], door, 0.125, -0.125); W.relief(lt, door.buffer(0.3, join_style=2).difference(door), 0.375, -0.125)
    gable_relief(W, st, -ac, ze2 - 0.01, (a1 - a0) / 2, FLOOR + 12.9, 0.125, -SKIN)
    W.relief(lt, Polygon([(-a1 - 0.2, ze2 - 0.2), (-a0 + 0.2, ze2 - 0.2), (-ac, FLOOR + 13.2)]).difference(Polygon([(-a1 + 0.4, ze2), (-a0 - 0.4, ze2), (-ac, FLOOR + 12.7)])), 0.375, -0.5)
    fr.wedge(sl, [(a0 + 0.2, -AISLE, ze2), (a1 - 0.2, -AISLE, ze2), (ac, -AISLE, FLOOR + 12.6), (a0 + 0.2, bw + 0.3, ze2), (a1 - 0.2, bw + 0.3, ze2), (ac, bw + 0.3, FLOOR + 12.6)])
    cross(fr, lt, ac, bw - 0.1, FLOOR + 13.0, 1.0, along='a')
    for a in (a0, a1): pinnacle(fr, lt, a, bw + 0.3, ze2 - 0.5, ze2 + 3.0, 0.35)
    # the east porch, polygonal under a pyramid roof (the east elevation)
    pol = [(22.5, AISLE), (22.5, 17.2), (24.6, 19.35), (27.7, 19.37), (30.1, 17.3), (30.1, AISLE)]
    zp = FLOOR + 10.3
    fr.prism(st, pol, FOUND, zp - 0.4)
    fr.prism(lt, [(a, b) for a, b in Polygon(pol).buffer(0.15, join_style=2).exterior.coords[:-1]], zp - 0.4, zp)
    fr.prism(sl, [(a, b) for a, b in Polygon(pol).buffer(0.1, join_style=2).exterior.coords[:-1]], zp, FLOOR + 15.6, taper=0.0, about=(26.3, 15.6))
    cross(fr, lt, 26.3, 15.6, FLOOR + 15.4, 1.0)
    for (a0, b0), (a1, b1) in zip(pol[1:5], pol[2:6]):
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2; t = np.array([a1 - a0, b1 - b0]); L = np.linalg.norm(t); t = t / L; n = np.array([t[1], -t[0]])
        q = lambda x, z, d: (am + t[0] * x + n[0] * d, bm + t[1] * x + n[1] * d, z)
        mesh, z1 = (C['door'], FLOOR + 3.6) if abs(b0 - b1) < 0.1 else (C['glass'], FLOOR + 8.0)
        zz0 = FLOOR + (0.0 if mesh is C['door'] else 5.0); w = 0.9 if mesh is C['door'] else 0.4
        f = [q(-w, zz0, 0.12), q(w, zz0, 0.12), q(w, z1, 0.12), q(0, z1 + w * 0.9, 0.12), q(-w, z1, 0.12)]
        prism_solid(fr, mesh, f, [q(x, z, -0.2) for x, z in ((-w, zz0), (w, zz0), (w, z1), (0, z1 + w * 0.9), (-w, z1))])
    # the promenade along the east side at the floor's level, on its arcade over the way into the crypt
    b0, b1 = AISLE, 16.2; pa0, pa1 = FRONT, 47.0
    fr.box(C['dark'], pa0, pa1, b0, b1 - 0.375, FOUND, FLOOR - 0.15)
    fr.box(C['dark'], pa0, pa1, b1 - 0.375, b1, FLOOR - 3.5, FLOOR - 0.15)
    Ep = fr.face('E', b1)
    arches = [pointed(a, FOUND, FLOOR - 3.2, 1.05, 1.3) for a in np.arange(pa0 + 2.4, pa1 - 1.0, 2.95)]
    Ep.relief(C['dark'], rect(pa0, FOUND, pa1, FLOOR - 0.15).difference(unary_union(arches)), 0.25, 0.0)
    for h in arches: Ep.relief(C['door'], h, -0.125, -0.5)
    fr.box(st, pa0, pa1, b1 - 0.4, b1 + 0.1, FLOOR - 0.15, FLOOR + 0.85)                      # its parapet
    for a in np.arange(pa0 + 0.9, pa1, 5.9): fr.box(st, a - 0.3, a + 0.3, b1 - 0.45, b1 + 0.15, FLOOR + 0.85, FLOOR + 1.4)


# ------------------------------------------------------------------ the podium and the steps to the square
def forecourt(fr, C):
    """The podium before the south front and the flight of 37 steps (the CMP) down to St Mary's Cathedral Square: an upper
    flight between the pedestals of the bronze statues of Cardinal Moran and Archbishop Kelly, then a wider lower flight;
    terraces either side behind parapets with piers (the orthophoto, the south elevation and photograph)."""
    dk, st, lt = C['dark'], C['stone'], C['light']
    fr.box(dk, -1.9, FRONT, -17.8, 19.0, FOUND, PODIUM)
    z = PODIUM; mid = 27.05; n1, n2 = 19, 18
    for k in range(n1):                                      # the upper flight, 12 m wide
        fr.box(dk, -1.9 - (k + 1) * 0.29, -1.9 - k * 0.29, -6.0, 6.0, FOUND, PODIUM - (k + 1) * (PODIUM - mid) / n1)
    a1 = -1.9 - n1 * 0.29
    for k in range(n2):                                      # the lower flight, 27 m wide
        fr.box(dk, a1 - (k + 1) * 0.37, a1 - k * 0.37, -12.8, 14.4, FOUND, mid - (k + 1) * (mid - SQUARE) / n2)
    for s, (b0, b1) in ((-1, (-21.5, -6.0)), (1, (6.0, 24.0))):      # the side terraces and their parapets with piers
        fr.box(dk, a1, -1.9, b0, b1, FOUND, 28.6)
        fr.box(st, a1, a1 + 0.45, b0, b1, 28.6, 29.6)
        for b in np.linspace(b0 + 0.3, b1 - 0.3, 6): fr.box(st, a1 - 0.1, a1 + 0.55, b - 0.35, b + 0.35, 28.6, 30.3)
        fr.box(st, -1.9, -1.45, min(s * 6.0, s * 17.8), max(s * 6.0, s * 17.8), PODIUM, PODIUM + 1.0)
        # the statue's pedestal at the head of the steps, and the figure
        fr.box(st, -2.2, -0.6, s * 6.3, s * 7.9, FOUND, PODIUM + 2.6)
        fr.box(lt, -2.35, -0.45, s * 6.15, s * 8.05, PODIUM + 2.6, PODIUM + 2.85)
        fr.prism(C['bronze'], octagon(-1.4, s * 7.1, 0.42), PODIUM + 2.85, PODIUM + 4.8, taper=0.75, about=(-1.4, s * 7.1))
        fr.prism(C['bronze'], octagon(-1.4, s * 7.1, 0.2), PODIUM + 4.8, PODIUM + 5.25)


# ------------------------------------------------------------------ the Chapter Hall
def chapter_hall(fr, C):
    """The Chapter Hall (1843-45): the CMP: "a rectangular stone building ... It has a steeply pitched roof clad with
    slates. The main hall section of the building, which is two storeys, measures approximately 20 metres by 9 metres. There
    is a single storey stone entrance porch across the northern end"; parapeted gable ends, a sculpture niche and cross on
    the north, a bellcote on the south; five large windows of nine lights in the east wall. Its plan from OSM (24.1 by 11.5
    m, the porch included); its heights are estimates scaled from the CMP's photographs (to about a metre)."""
    st, lt, dk, sl = C['stone'], C['light'], C['dark'], C['slate']
    a0, a1, ap, b0, b1 = 64.2, 84.3, 88.3, 67.1, 78.6; bc = (b0 + b1) / 2; ze, zr = CH_FLOOR + 8.5, CH_FLOOR + 15.0
    fr.box(st, a0 + SKIN, a1 - SKIN, b0 + SKIN, b1 - SKIN, CH_FOUND, ze)
    for side, at, su, (u0, u1) in (('E', b1, 1, (a0, a1)), ('W', b0, -1, (a0, a1))):
        W = fr.face(side, at); lo, hi = sorted((su * u0, su * u1))
        ws = [rect(x - 1.0, CH_FLOOR + 1.2, x + 1.0, CH_FLOOR + 6.6) for x in np.linspace(lo + 2.2, hi - 2.2, 5)] if side == 'E' else []
        skin(W, st, C['glass'], rect(lo, CH_FOUND, hi, ze), ws)
        for h in ws:
            x0, y0, x1, y1 = h.bounds
            W.relief(lt, rect(x0, (y0 + y1) / 2 - 0.09, x1, (y0 + y1) / 2 + 0.09), -0.125, -0.375)     # its transom
            W.relief(lt, rect(x0 - 0.2, y1, x1 + 0.2, y1 + 0.3), 0.25, -0.0625)
        W.relief(lt, rect(lo - 0.1, ze - 0.35, hi + 0.1, ze + 0.125), 0.25, -0.5)
    for side, at, su in (('S', a0, 1), ('N', a1, -1)):
        W = fr.face(side, at); c = su * bc; lo, hi = sorted((su * b0, su * b1))
        out = rect(lo, CH_FOUND, hi, ze).union(Polygon([(lo, ze - 0.01), (hi, ze - 0.01), (c, zr + 0.5)]))
        hs = [pointed(c, CH_FLOOR + 9.0, CH_FLOOR + 11.0, 0.5, 0.8)] if side == 'N' else [rect(c - 0.9, CH_FLOOR + 1.2, c + 0.9, CH_FLOOR + 6.6)]
        skin(W, st, C['glass'] if side == 'S' else dk, out, hs if side == 'S' else [], [] if side == 'S' else [(hs[0], dk)])
        W.relief(lt, Polygon([(lo - 0.2, ze - 0.2), (hi + 0.2, ze - 0.2), (c, zr + 0.8)]).difference(Polygon([(lo + 0.4, ze), (hi - 0.4, ze), (c, zr + 0.3)])), 0.25, -1.0)
    fr.wedge(sl, [(a0 + 0.3, b0 - 0.3, ze), (a0 + 0.3, b1 + 0.3, ze), (a0 + 0.3, bc, zr), (a1 - 0.3, b0 - 0.3, ze), (a1 - 0.3, b1 + 0.3, ze), (a1 - 0.3, bc, zr)])
    cross(fr, lt, a1 + 0.1, bc, zr + 0.7, 1.1)
    fr.box(st, a0 - 0.05, a0 + 0.9, bc - 0.8, bc + 0.8, zr + 0.4, zr + 2.0)                    # the bellcote on the south gable
    fr.box(dk, a0 - 0.15, a0 + 1.0, bc - 0.4, bc + 0.4, zr + 0.7, zr + 1.6)
    fr.prism(lt, [(a0 - 0.15, bc - 0.95), (a0 + 1.05, bc - 0.95), (a0 + 1.05, bc + 0.95), (a0 - 0.15, bc + 0.95)], zr + 2.0, zr + 2.9, taper=0.0, about=(a0 + 0.45, bc))
    cross(fr, lt, a0 + 0.45, bc, zr + 2.8, 0.8)
    # the porch across the north end: castellated, three doorways
    zq = CH_FLOOR + 4.3; pb0, pb1 = b0 + 0.4, b1 - 0.4
    fr.box(st, a1 - 0.3, ap - SKIN, pb0 + SKIN, pb1 - SKIN, CH_FOUND, zq)
    N = fr.face('N', ap); doors = [pointed(-x, CH_FLOOR, CH_FLOOR + 2.0, 0.6, 0.9) for x in np.linspace(pb0 + 2.2, pb1 - 2.2, 3)]
    skin(N, st, dk, rect(-pb1, CH_FOUND, -pb0, zq), [], [(h, C['door']) for h in doors]); mould(N, lt, doors)
    fr.box(st, a1 - 0.3, ap, pb0, pb0 + SKIN, CH_FOUND, zq); fr.box(st, a1 - 0.3, ap, pb1 - SKIN, pb1, CH_FOUND, zq)
    fr.box(lt, a1 - 0.3, ap + 0.15, pb0 - 0.15, pb1 + 0.15, zq, zq + 0.3)
    fr.box(C['lead'], a1, ap - 0.4, pb0 + 0.4, pb1 - 0.4, zq + 0.3, zq + 0.5)
    for b in np.linspace(pb0 + 0.3, pb1 - 0.3, 9): fr.box(st, ap - 0.45, ap + 0.1, b - 0.3, b + 0.3, zq + 0.3, zq + 1.0)
