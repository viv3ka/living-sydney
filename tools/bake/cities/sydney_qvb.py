"""The Queen Victoria Building, George Street (George McRae, City Architect, 1893-98; Romanesque Revival): the whole block
between George, Druitt, York and Market Streets, hand-built as painted pieces (cities/painted.py) in the shared sandstone
palette's manner (cities/heritage.py).

What it is, from the outside: a sandstone block 187 m long and 29 to 30 m wide. Its two long fronts, to George Street (east)
and York Street (west), are arcades of round-arched bays between clustered columns, three storeys over shopfronts and a
cantilevered awning, under a frieze of small arches, a cornice and a parapet with ball finials. In the middle of each, under
the dome, the entrance: a great round arch from the pavement to the first floor, a fan of stained glass over three doorways
between trachyte columns, and over it a round pedestal corbelled out at the frieze carrying a marble allegorical group above
the parapet. At each end, Druitt Street (south) and Market Street (north), a pavilion rises a storey higher, its middle bay a
great fanlight over the awning, with round turrets corbelled out high on its attic at its bay divisions (those beside a
cupola topped by little copper lanterns) and four copper cupolas at its corners. The great dome stands over the middle on a
plain drum and an arcaded drum, with a lantern; four cupolas on towers ring it, and a pair of cupolas on towers stands on each
long front halfway to each end: twenty cupolas in all. The roofs are pale grey metal: down the middle a raised gabled range
over the galleries' glass vault, glazed down its George Street slope with dormers along its York Street slope, and to the
George Street side a row of small pitched roofs across the building.

Sources
  OpenStreetMap (fetched 2026-12): the footprint (way 40717424) and its building:part outlines: the two end pavilions
    (568422314 south, 18.5 m deep; 568422315 north, 16.8 m deep), the dome (568422349, a circle 21.8 m across: the drum's
    base) and its lantern (568422351), and twenty domed parts (568422316-568422347), the cupolas. Their centres, in the
    building's own frame below, are CUPOLAS; they fix the count and the plan of every cupola. Their diameters sort them:
    the eight on the end pavilions 6.5 to 7.0 m, the four round the dome 6.7 to 6.9 m, the eight halfway along the long
    fronts 6.0 to 6.6 m (CUP).
  NSW 5 m elevation model (bare earth, m AHD): GROUND_GEORGE, GROUND_YORK. George Street falls 2.2 m from Druitt Street to
    Market Street; York Street hardly at all.
  City of Sydney, "Celebrating 120 years of the Queen Victoria Building" (2018): the dome about 19 m across outside, the top
    of the cupola 58 m above the ground. Mott MacDonald's condition assessment (City of Sydney, 2019) says 20 m across; a
    personal blog repeats 60 m. 19 m and 58 m are used.
  Wikipedia (and the State Heritage Register text it follows): 190 by 30 m (the footprint gives 186.7 by 29.0-30.1 m and is
    used), twenty smaller copper domes, the 1917 cantilevered awning, the marble groups over the George and York entrances,
    trachyte columns at the entrances.
  Photographs on Wikimedia Commons, matched by eye, named below by the tag in brackets: [aerials] "QBV from above" (from the
    south, 2019), "Sydney (AU), View from Sydney Tower, Queen Victoria Building -- 2019 -- 3127" and "-- 3153" (from the
    east), "Victoria Buildings in Sydney taken from the 36th floor of the Hilton lounge", "Different buildings seen from the
    Sydney Tower" (roof plan, cupolas, the raised roof); [Market] "Queen Victoria Building, northeast view 20230206 1";
    [Druitt] "Queen Victoria Building, Sydney, 2022, 01" (the Druitt Street end square on); [entrance] "Sydney Queen
    Victoria Building Eastern entrance"; [panorama] "QVB Panorama"; [George] "Sydney Queen Victoria Building seen from the
    northeast" and the other street views along George and York Streets ("AUS Sydney, Central Business District, York Street
    005"). Colours were sampled from them in sunlight (the medians quoted beside each colour).
  Two square-on photographs supplied by the user (2026-12): [entrance2], the central entrance of the long fronts from the
    George Street kerb, people in it for scale (about 60 px a metre); [end2], the middle of an end front from the awning to
    the cupolas, looking steeply up (its widths are used, scaled by the middle bay; its heights are foreshortened, so the
    storeys stay those read square on in [Druitt]). The entrances, the end fronts' middle bays, their narrow bays' windows,
    the frieze and the attics follow these; the same design is carried to the twin front (York Street, Market Street).

What is measured and what is read off photographs
  Published: the dome's diameter (19 m) and the height of the top of its lantern (58 m above the ground, taken at George
    Street's middle, 21.3 m AHD). Footprint and ground: from OpenStreetMap and the elevation model, to about 0.5 m.
  Read off photographs, scaled by the 30 m width of the Druitt Street end seen square on (24 px a metre in the copy used),
    by people (1.7 m) in [entrance], by a cupola's 6.8 m and by the dome's 19 m, good to about a metre: every storey height
    (H), the end pavilions' attic, the turrets (corbel 4 m above the cornice, drum 2.1 m across), the cupolas' drums and domes (each dome rises
    about its radius: a near hemisphere; tops 29 to 33 m above the ground), and the split of the great dome's 57 m between plain drum, arcaded drum, dome and lantern. The
    long fronts' bays (about 5.9 m: twelve each side of the central entrance) and the end fronts' five-part rhythm are
    counted off the photographs; the real fronts vary the bays more than this does.
  From [entrance2]: the entrance's piers (1.6 m), columns (1.42 and 3.55 m off the middle, 0.76 m thick, capitals 5.3 m
    up), the great arch (3.95 m inside, springing 5.6 m up, archivolt to 4.95 m), its three lights, seven petals and the
    corbel table (11.6 to 12.6 m), to about 0.2 m. From [end2]: the end fronts' fanlight (2.0 m, its arch to 3.0 m), the
    four lights over it in two pairs, the narrow bays' windows and the frieze's arcades and carved panel, to about 0.3 m.
  Estimated, with nothing better than a judgement: the marble groups' size (about 5 m tall, against the pedestal), the
    raised roof's section (11 m wide, 2.4 m from eaves to ridge) and its dormers' spacing.
Simplified: the carving (all of it: the archivolts are stepped bands, the spandrels and frieze panels raised panels), the balustrades (solid parapets here), the cupola drums' little windows, the dome's
paired columns (single here), the roof's plant, the shopfronts (one square-headed pane a bay under the awning; the
entrance's neighbours really have round-headed shop arches). The marble groups are
masses of the right size. Panes are not cut one by one: a sheet of glass stands behind each front, clear of it, seen at the
back of every opening's reveal. The sandstone is warmer than heritage.STONE in every photograph and the coppers paler and
greener than heritage.COPPER, so the building has its own stone, copper and roof colours; the glass and doors are the shared
ones.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.heritage import WINDOW, DOOR

# ---- where it stands: the footprint's four corners (OpenStreetMap way 40717424), (lon, lat)
CORNERS = dict(sw=(151.2065772, -33.8726159), se=(151.2068901, -33.8726057),    # York / Druitt, George / Druitt
               nw=(151.2064809, -33.8709347), ne=(151.2068063, -33.8709241))    # York / Market, George / Market
# The model is built in the building's own frame: X across it (0 on the centre line, + toward George Street, east), Y along
# it (0 at the Druitt Street front, + toward Market Street, north), z metres AHD. The corners above are mapped bilinearly onto
# X = +-WID/2, Y = 0..LEN, so the streets' slight splay (29.0 m wide at Druitt Street, 30.1 m at Market Street) is kept.
WID, LEN = 29.55, 186.7
# ground, m AHD, along George and York Streets (Y, z): the NSW 5 m elevation model at the kerb line
GROUND_GEORGE = [(0, 22.50), (45, 22.02), (94, 21.31), (145, 20.70), (187, 20.26)]
GROUND_YORK = [(0, 22.06), (45, 21.95), (94, 22.14), (145, 21.87), (187, 21.56)]
Z0 = 22.3                       # the ground floor, level with Druitt Street; heights below are above it
ZB = 17.5                       # every wall goes down to here, 2.7 m below the lowest ground (Market and George Streets)
PAV_S, PAV_N = 18.5, 16.8       # depths of the end pavilions (OSM building:parts 568422314 and 568422315)
ENTRY = (88.6, 98.6)            # the central entrance bay of each long front, under the dome (Y)
SPRING2 = 13.1                  # the springing of the end fronts' four-light group and their narrow bays' upper lights, above Z0
                                # (square on in [Druitt]: the lights stand on the shelf at 10.6, their arches' crowns 14.5)
# heights above Z0 (read off photographs; see the header)
H = dict(awning=4.45, awning_top=4.95, awning_out=3.4,  # cantilevered awning: underside and top at the wall, projection
         ground=5.6,                                    # top of the shop storey
         w1=(6.4, 9.9),                                 # first-floor windows
         w2=(10.9, 12.5),                               # second-floor windows: sill and springing (round heads)
         arch=12.7,                                     # springing of each bay's great arch
         frieze=(15.5, 18.0),                           # frieze of small arches (long fronts) or oculi (pavilions)
         cornice=18.9,                                  # top of the main cornice; the roofs' level
         parapet=20.0,                                  # long fronts' parapet
         attic=(19.7, 23.4),                            # pavilions' attic windows: sill and springing
         attic_top=26.6,                                # pavilions' parapet
         deck=26.2)                                     # pavilions' roof
# the great dome (19 m across, top of the lantern 58 m above George Street's middle: 57.0 above Z0)
DOME_C = (0.0, 93.6)            # OSM 568422349's centre in the building's frame
DOME = dict(podium=21.6, drum=(10.6, 28.6), ring=(10.95, 29.2), arcade=(10.0, 37.4), bays=20, cornice=(10.5, 38.1),
            shell=(9.55, 0.4, 8.9), lantern=48.0, lantern_top=51.8, cap=54.6, top=57.0)
# (radius and top of the plain drum, its cornice, the arcaded drum and its cornice; the dome's radius, stilt and rise; the
# lantern's floor, entablature, the top of its cap and of the spike. The dome rises about as high as the arcade, and the
# plain drum stands about as high again above the roofs, in the photographs from the south and the east.)
# the cupolas: (X, Y) of each (OSM's domed parts), the height above Z0 of the roof or tower it stands on, and its kind
CUPOLAS = [(x, y, 26.2, 'end') for x, y in ((10.9, 3.7), (-10.8, 3.9), (10.7, 14.6), (-10.7, 14.7),
                                            (10.8, 173.5), (-10.6, 173.6), (10.6, 182.9), (-10.6, 183.0))] + \
          [(x, y, 23.0, 'pair') for x, y in ((10.7, 44.3), (-10.5, 45.0), (10.8, 54.4), (-10.5, 54.8),
                                             (11.1, 132.6), (-11.2, 133.2), (11.1, 142.6), (-11.3, 143.0))] + \
          [(x, y, 24.0, 'dome') for x, y in ((10.8, 83.8), (-11.1, 84.3), (11.1, 103.4), (-11.2, 102.9))]
TOWER = 7.0                     # side of the square tower each long front's cupola stands on

QVB_STONE = '#c99c6e'           # the QVB's sandstone in the sun: warmer and pinker than heritage.STONE in every photograph
QVB_STONE_DARK = '#a77b56'      # its plinth, string courses' shadows, the backs of things
QVB_STONE_LIGHT = '#dab68c'     # cornices, columns, turrets: the carved work that catches the light
QVB_COPPER = '#9db89f'          # the great dome: pale verdigris ([aerials] in sun: #a2b298 to #c0e1b6)
CUPOLA_COPPER = '#9ea67f'       # the cupolas: verdigris streaked with bronze, more olive than the dome ([aerials], [Druitt]: #a2ab84 to #aab384)
DOME_RIB = '#86a38c'            # the great dome's ribs, a little darker than its sheet
COPPER_DARK = '#5c7c69'         # the cupolas' drums: older, darker copper
QVB_ROOF = '#b3b8b6'            # the roofs: pale grey metal sheet ([aerials]: #b8beb8 to #c8cfd0 in sun)
SHADOW = '#6f523b'              # the long fronts' frieze of little arches, deep in its own shadow
TRACHYTE = '#7c7d68'            # the entrances' columns, polished grey-green trachyte ([entrance2] in shade: #5d5c47)
STAINED = '#33382a'             # stained glass seen from outside: dark green-brown ([entrance2]: #272621 to #2d2f2a)
LAMP = '#ffe2a8'                # the entrance's hanging lamps
AWNING = '#d6c4a4'              # the awning, cream
BALL = '#86563f'                # the parapet's ball finials, a dark red-brown
MARBLE = '#ebe6dc'              # the allegorical groups
ROOF_LIGHT = '#c9cfcd'          # the raised roof's glazed slope: white bars and blinds under the glass read white from above ([aerials])


def ground(X, Y):
    """Ground (m AHD) at a point in the building's frame, between the two long streets' profiles."""
    g, y = np.interp(Y, *zip(*GROUND_GEORGE)), np.interp(Y, *zip(*GROUND_YORK)); t = np.clip(X / WID + .5, 0, 1)
    return y + (g - y) * t


def lwall(X, Y, N, z=Z0):
    """A Wall (cities/painted.py) in the building's frame: standing at (X, Y), facing N (a unit (X, Y) vector), w above z."""
    o = Wall.__new__(Wall); o.O = np.array([X, Y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


PLAN = lwall(0, 0, (0, -1), 0.0)    # a frame whose (u, -d) is (X, Y) and w is z AHD: for prisms drawn in plan


def plan_prism(m, ring, z0, z1, taper=1.0):
    PLAN.prism(m, [(x, -y) for x, y in ring], z0, z1, taper)


def sq(cx, cy, h): return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]


def revolve(m, cx, cy, prof, n=16, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the axis at the bottom, out and
    up and back to the axis at the top (a point with radius 0 is on the axis). Wound outward."""
    prof = list(prof)
    if prof[0][0] > 1e-6: prof.insert(0, (0.0, prof[0][1]))
    if prof[-1][0] > 1e-6: prof.append((0.0, prof[-1][1]))
    t = a0 + np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, z in prof:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, z)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, z))); rings.append(list(range(k, k + n)))
    F = []
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(f)) == 3: F.append(f)
    m.add(np.array(V), np.array(F))


def sphere(m, cx, cy, zc, r, n=6, k=3):
    revolve(m, cx, cy, [(r * math.sin(a), zc - r * math.cos(a)) for a in np.linspace(0, np.pi, k + 1)], n)


def arched(u0, u1, w0, spring, k=6):
    """A round-headed opening from u0 to u1, its sill at w0 and its head springing at `spring`."""
    c, r = (u0 + u1) / 2, (u1 - u0) / 2
    return Polygon([(u0, w0), (u1, w0)] + [(c + r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, np.pi, k + 1)])


def half_ring(c, spring, r0, r1, k=10):
    a = np.linspace(0, np.pi, k + 1)
    return Polygon([(c + r1 * math.cos(t), spring + r1 * math.sin(t)) for t in a] + [(c + r0 * math.cos(t), spring + r0 * math.sin(t)) for t in a[::-1]])


# ------------------------------------------------------------------ the fronts
PIER = 0.9          # the clustered columns between bays
DEPTH = 0.6         # a front's thickness: the depth of every window's reveal
PLATE = (-DEPTH - .25, -DEPTH - .1)     # the glass sheet behind a front: (back, front) in the front's d
CORE = DEPTH + .3                       # the core stands this far behind a front, clear of the sheet


def fronts():
    """Each street front: its frame (u along it, from the left of someone facing it), its length and its bays (u0, u1, kind,
    windows a storey)."""
    L, W = LEN, WID
    def long_bays():
        b = [(0, 7.25, 'pav', 4), (7.25, 11.25, 'pava', 2), (11.25, PAV_S, 'pav', 4)]
        for y0, y1 in ((PAV_S, ENTRY[0]), (ENTRY[1], L - PAV_N)):
            e = np.linspace(y0, y1, 13); b += [(e[i], e[i + 1], 'long', 2) for i in range(12)]
        b.insert(15, (ENTRY[0], ENTRY[1], 'entry', 0))
        a = (PAV_N - 4) / 2; y = L - PAV_N
        return sorted(b + [(y, y + a, 'pav', 3), (y + a, y + a + 4, 'pava', 2), (y + a + 4, L, 'pav', 3)])
    ends = [(0, 7.5, 'pav', 4), (7.5, 11.5, 'pava', 2), (11.5, W - 11.5, 'pentry', 4), (W - 11.5, W - 7.5, 'pava', 2), (W - 7.5, W, 'pav', 4)]
    lb = long_bays()
    return [('george', lwall(W / 2, 0, (1, 0)), L, lb, (0, L), lambda u: (W / 2, u)),
            ('york', lwall(-W / 2, L, (-1, 0)), L, [(L - u1, L - u0, k, n) for u0, u1, k, n in lb][::-1], (0, L), lambda u: (-W / 2, L - u)),
            ('druitt', lwall(-W / 2, 0, (0, -1)), W, ends, (DEPTH, W - DEPTH), lambda u: (u - W / 2, 0)),
            ('market', lwall(W / 2, L, (0, 1)), W, ends, (DEPTH, W - DEPTH), lambda u: (W / 2 - u, L))]


def runs(bays, keep):
    """The stretches (u0, u1) of consecutive bays whose kind `keep` accepts."""
    out = []
    for u0, u1, k, n in bays:
        if not keep(k): continue
        if out and abs(out[-1][1] - u0) < .01: out[-1][1] = u1
        else: out.append([u0, u1])
    return out


def window_us(u0, u1, n, ww=1.05, gap=0.45):
    c = (u0 + u1) / 2; span = u1 - u0 - PIER; ww = min(ww, (span - 0.9 - (n - 1) * gap) / n)
    return [c + (i - (n - 1) / 2) * (ww + gap) for i in range(n)], ww


def front(p, name, W, length, bays, span, at, C):
    """One street front: the wall with its openings cut, and the columns, strings, cornice, parapet and awning laid on it.
    The panes are not cut one by one: a sheet of glass stands behind the whole front (and a dark band behind its frieze),
    seen through every opening at the back of a reveal as deep as the wall."""
    stone, light, dark = C['stone'], C['light'], C['dark']
    holes, doors, piers = [], [], set()
    for i, (u0, u1, kind, n) in enumerate(bays):
        c = (u0 + u1) / 2; g = float(ground(*at(c))) - Z0; pav = kind.startswith('p')
        xs, ww = window_us(u0, u1, n) if n else ([], 0)
        # the shop storey: one shopfront between the piers, or the entrance under its arch
        if kind == 'entry': entrance(W, c, g, C, holes, doors)
        elif kind == 'pentry': end_centre(W, c, C, holes)
        else:                                          # a shopfront between the piers; its sill varies by up to 0.1 m from bay to bay,
            jit = .1 * (math.sin(i * 12.9898 + len(name)) * 43758.5453 % 1)   # as if at random: on the ground's straight slopes the
            holes.append(rect(u0 + PIER / 2 + .15, g + .25 + jit, u1 - PIER / 2 - .15, H['awning'] + .05))   # sills fall on one line,
                                                       # which earcut fills with triangles of no area, leaving the wall open)
        # first and second floors: each first-floor window and the one over it is one opening, the string course its transom
        # (the pavilions' narrow bays, [Druitt] and the end-front photograph: a pair of tall square-headed windows, then over
        # the string a pair of round-headed lights under the great arch; elsewhere the two are one opening, the string its transom)
        if kind == 'pentry': xs = []
        for x in xs:
            if kind == 'pava': holes += [rect(x - ww / 2, H['ground'] + .15, x + ww / 2, H['w1'][1]), arched(x - ww * .42, x + ww * .42, H['w2'][0] - .05, SPRING2, 4)]
            else: holes.append(arched(x - ww / 2, x + ww / 2, H['w1'][0], H['w2'][1], 4))
        for x0, x1 in zip(xs, xs[1:]):
            m = (x0 + x1) / 2; W.box(light, m - .16, m + .16, H['w1'][0] - .2, H['w2'][1] + .15, 0, .26)          # colonnettes
        if kind in ('long', 'pava'):                     # the great arch over the bay, with an oculus in its head
            R = (u1 - u0 - PIER) / 2 - .1; spring, oc = (SPRING2, SPRING2 + .75) if kind == 'pava' else (H['arch'], H['arch'] + (R - .4) * .62)
            W.relief(light, half_ring(c, spring, R - .35, R, 5), .3, -.1)
            holes.append(Polygon([(c + (.22 if kind == 'pava' else .38) * math.cos(a), oc + (.22 if kind == 'pava' else .38) * math.sin(a)) for a in np.arange(6) * math.pi / 3]))
        # the frieze: a row of small arches on the long fronts and the pavilions' narrow bays, oculi in the pavilions' wide bays,
        # a carved panel over the end fronts' middle
        if kind == 'pava':
            for x in np.linspace(u0 + PIER / 2 + .4, u1 - PIER / 2 - .4, 5): holes.append(arched(x - .27, x + .27, 15.85, 16.85, 3))
        elif kind == 'pentry': W.box(light, u0 + PIER / 2 + .1, u1 - PIER / 2 - .1, 15.95, 17.25, -.2, .15)
        if kind in ('pava', 'pentry'):                 # brackets under the band over the relieving arches ([end2])
            for x in np.linspace(u0 + PIER / 2 + .2, u1 - PIER / 2 - .2, int((u1 - u0 - PIER) / .7) + 1): W.box(light, x - .1, x + .1, 14.6, 15.3, 0, .26)
        elif pav:
            for x in np.linspace(u0 + 1.2, u1 - 1.2, max(2, n)): holes.append(Polygon([(x + .42 * math.cos(a), 16.75 + .42 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + math.pi / 6]))
        else:
            holes.append(rect(u0 + PIER / 2 + .3, 16.0, u1 - PIER / 2 - .3, 17.1))                               # a recessed band,
            for x in np.linspace(u0 + PIER / 2 + .3, u1 - PIER / 2 - .3, 4)[1:-1]: W.box(light, x - .13, x + .13, 16.0, 17.1, -.3, -.05)   # its colonnettes
        # clustered columns at the bay's edges (each drawn once, though two bays share it), the capitals under the arches
        for e in (u0, u1):
            if span[0] - .1 < e < span[1] + .1 and round(e, 2) not in piers:
                piers.add(round(e, 2)); e = min(max(e, span[0] + PIER / 2), span[1] - PIER / 2)
                W.box(light, e - PIER / 2, e + PIER / 2, g - .3 if kind != 'entry' else H['ground'] - .2, H['frieze'][0] + .12, 0, .4)
                W.box(light, e - PIER / 2 - .12, e + PIER / 2 + .12, H['arch'] - .45, H['arch'], 0, .55)
        W.box(dark, max(u0, span[0]) - (.16 if u0 < .1 else 0), min(u1, span[1]) + (.16 if u1 > length - .1 else 0), g - .4, g + .25, 0, .16)                                       # plinth
        if not pav and u0 > min(PAV_S, PAV_N) - .1:
            W.box(stone, u0 - .35, u0 + .35, H['parapet'] + .25, H['parapet'] + .75, -.5, .05)                    # a ball on each pier
            sphere(C['ball'], *W.P(u0, H['parapet'] + 1.13, -.22)[:2], Z0 + H['parapet'] + 1.13, .38, 5)
    # string courses and the cornice, the whole length; the coping over the long runs; the awning, broken at the entrances
    gap = next(((u0 + .55, u1 - .55) for u0, u1, k, n in bays if k == 'entry'), None)
    for w0, w1, d in ((H['ground'] - .35, H['ground'], .3), (H['w2'][0] - .45, H['w2'][0] - .15, .1), (H['frieze'][0] - .25, H['frieze'][0], .16),
                      (H['frieze'][1] - .3, H['frieze'][1], .25), (H['frieze'][1], H['cornice'] - .45, .4), (H['cornice'] - .45, H['cornice'] + .12, .7)):
        e = d if name in ('george', 'york') else 0          # the long fronts' courses return round the corners, and the two
        for a, b in ([(span[0] - e, gap[0]), (gap[1], span[1] + e)] if gap and w1 < 11 else [(span[0] - e, span[1] + e)]):   # lower ones
            W.box(light if d >= .3 else stone, a, b, w0, w1, -DEPTH + .15, d)          # stop at the entrance (backs buried in the wall)
    for u0, u1, k, n in bays:                      # the cornice breaks forward over the end fronts' middle, on brackets
        if k == 'pentry':
            W.box(light, u0, u1, H['cornice'] - .55, H['cornice'] + .12, -.3, 1.0)
            for x in np.linspace(u0 + .3, u1 - .3, 6): W.box(light, x - .12, x + .12, H['cornice'] - 1.1, H['cornice'] - .55, 0, .85)
    for a, b in runs(bays, lambda k: not k.startswith('p')):
        W.box(light, a, b, H['parapet'], H['parapet'] + .25, -DEPTH - .1, .1)
        if b < length - .1: W.box(C['stone'], b - .35, b + .35, H['parapet'] + .25, H['parapet'] + .75, -.5, .05); sphere(C['ball'], *W.P(b, H['parapet'] + 1.13, -.22)[:2], Z0 + H['parapet'] + 1.13, .38, 5)
    for a, b in runs(bays, lambda k: k != 'entry'):
        if name in ('george', 'york'): a, b = (a - H['awning_out'] if a < .1 else a), (b + H['awning_out'] if b > length - .1 else b)
        W.box(C['awning'], a, b, H['awning'], H['awning_top'], 0, H['awning_out'])
        W.box(C['awning'], a, b, H['awning'] - .35, H['awning'] + .1, H['awning_out'] - .18, H['awning_out'])
    tops = [(u0, u1, H['cornice'] if k.startswith('p') else H['parapet']) for u0, u1, k, n in bays]
    outline = union_all([rect(max(u0, span[0]), ZB - Z0, min(u1, span[1]), t) for u0, u1, t in tops])
    W.relief(stone, outline.difference(union_all(holes)), 0, -DEPTH)
    # behind it, clear of its back by a gap of 0.1 m (nothing coplanar), the glass and the frieze's shadow
    lo, hi = (.7, length - .7) if name in ('george', 'york') else span         # inside the end walls
    W.box(C['glass'], lo, hi, ZB - Z0, 15.85, *PLATE)
    for pav, col in ((False, 'shadow'), (True, 'recess')):   # behind the frieze: the long fronts' little arches are shadowed
        for a, b in runs(bays, lambda k: k.startswith('p') == pav): W.box(C[col], max(a, lo), min(b, hi), 15.85, 17.4, *PLATE)   # stone, the oculi dark
    if doors: W.relief(C['door'], union_all(doors), -.4, -.55)


def entrance(W, c, g, C, holes, doors):
    """A long front's central entrance, drawn from the square-on photograph of it ([entrance2]; scaled by the people in it,
    about 60 px a metre, and by the bay's 10 m between pier centres; heights from the pavement, g): rusticated piers 1.6 m
    wide each side; four stout polished columns (1.42 and 3.55 m off the middle, 0.76 m thick) on tall pedestals with carved
    capitals, carrying an entablature 5.3 to 5.75 m up; over it, inside a great round arch (3.95 m inside, springing 5.6 m up,
    its carved archivolt three stepped bands to 4.95 m), three round-headed stained-glass lights in their own moulded arches,
    the middle one wider and taller, and round the middle one a fan of seven petal-shaped lights with round heads between
    little radial colonnettes; carved spandrels; a corbel table of small arches on brackets at 11.6 to 12.6 m, a tablet, and
    the round pedestal's corbel, the pedestal rising through the cornice to carry the marble group above the parapet."""
    L, st = C['light'], C['stone']; sp, r = g + 5.6, 3.95
    holes.append(union_all([rect(c - r, g + .05, c + r, sp), Point(c, sp).buffer(r, 10).intersection(rect(c - r, sp, c + r, sp + r))]))
    for r0, r1, d in ((r, r + .35, .12), (r + .35, r + .75, .3), (r + .75, r + 1.0, .45)): W.relief(L, half_ring(c, sp, r0, r1, 14), d, -.1)
    for s in (-1, 1):                              # the rusticated piers: courses alternately proud, an impost block on top
        for i, (w0, w1) in enumerate(zip(np.linspace(g - .3, g + 5.3, 6)[:-1], np.linspace(g - .3, g + 5.3, 6)[1:])):
            W.box(st if i % 2 else L, *sorted((c + s * r, c + s * 5.55)), w0, w1, 0, .45 if i % 2 == 0 else .33)
        W.box(L, *sorted((c + s * (r - .05), c + s * 5.65)), g + 5.3, g + 5.75, -.1, .6)
        for k, x in enumerate((4.55, 5.0, 5.45)):  # the clustered colonnettes above, up to the corbel table, with a band
            W.box(L, c + s * x - .14, c + s * x + .14, g + 5.75, g + 11.6, .4, .68)
        W.box(L, *sorted((c + s * 4.35, c + s * 5.65)), g + 8.5, g + 8.75, .3, .78); W.box(L, *sorted((c + s * 4.35, c + s * 5.65)), g + 11.3, g + 11.6, .3, .8)
    for x in (-3.55, -1.42, 1.42, 3.55):           # the columns: pedestal, polished shaft, sandstone capital
        W.box(L, c + x - .5, c + x + .5, g - .3, g + 1.6, -.4, .45)
        px, py, _ = W.P(c + x, 0, -.05)
        revolve(C['trachyte'], px, py, [(.47, Z0 + g + 1.6), (.38, Z0 + g + 1.8), (.38, Z0 + g + 4.85)], 8)
        revolve(L, px, py, [(.4, Z0 + g + 4.85), (.62, Z0 + g + 5.3)], 8)
    W.box(L, c - r, c + r, g + 5.3, g + 5.75, -.45, .45)                                                     # the entablature
    W.box(L, c - r, c + r, g + 2.7, g + 3.0, -.4, -.2); doors.append(rect(c - r, g + .05, c + r, g + 2.7))       # transom, doors
    for x in (-1.42, 1.42):                        # lamps hung from the middle columns
        L.beam(W.P(c + x, g + 4.5, .3), W.P(c + x, g + 4.5, .75), W.U, .15, .15); sphere(C['lamp'], *W.P(c + x, 0, .65)[:2], Z0 + g + 4.1, .22, 6, 3)
    # the tympanum: a stone screen pierced by the lights and the petals, the stained glass set in them
    cl = arched(c - .95, c + .95, sp + .15, sp + .6, 6); sl = [arched(c + s * 2.45 - .7, c + s * 2.45 + .7, sp + .15, sp + .2, 4) for s in (-1, 1)]
    O = np.array([c, sp + .6]); petals = []
    for t in np.radians(np.linspace(21, 159, 7)):
        e, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); h = math.tan(math.radians(8.5))
        head = [O + 2.75 * e + .41 * (math.cos(a) * -q + math.sin(a) * e) for a in np.linspace(0, np.pi, 5)]
        petals.append(Polygon([O + 1.6 * e - 1.6 * h * q] + head + [O + 1.6 * e + 1.6 * h * q]))
    lights = union_all([cl] + sl + petals)
    W.relief(st, Point(c, sp).buffer(r, 10).intersection(rect(c - r, sp, c + r, sp + r)).difference(lights), -.25, -.6)
    W.relief(C['stained'], lights, -.4, -.55)
    W.relief(L, half_ring(c, sp + .6, .95, 1.45, 8), -.1, -.4)
    for s in (-1, 1): W.relief(L, half_ring(c + s * 2.45, sp + .2, .7, 1.0, 6), -.1, -.4)
    for t in np.radians(np.linspace(21, 159, 7)[:-1] + 11.5):
        e = np.array([math.cos(t), math.sin(t)]); a0, a1 = O + 1.5 * e, O + 3.0 * e
        L.beam(W.P(a0[0], a0[1], -.2), W.P(a1[0], a1[1], -.2), W.N, .16, .2)
    for s in (-1, 1):                              # carved spandrels: raised panels
        W.relief(L, rect(min(c + s * 1.3, c + s * 4.4), g + 8.3, max(c + s * 1.3, c + s * 4.4), g + 11.45).difference(Point(c, sp).buffer(r + 1.1, 16)), .2, -.1)
    # the corbel table: brackets on a dark band, its cornice; a tablet; then the pedestal
    W.box(C['recess'], c - 5.7, c + 5.7, g + 11.6, g + 12.35, -.1, .12)
    for x in np.linspace(c - 5.7, c + 5.7, 19)[1:-1]: W.box(L, x - .1, x + .1, g + 11.45, g + 12.35, 0, .3)
    W.box(L, c - 5.9, c + 5.9, g + 12.35, g + 12.7, -.2, .45); W.box(L, c - 1.0, c + 1.0, g + 12.95, g + 13.55, -.1, .12)
    half = lambda rr, k=8: [(c + rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(0, np.pi, k + 1)] + [(c - rr, -.2), (c + rr, -.2)]
    W.prism(L, half(.6), g + 13.6, g + 14.6, taper=2.6, about=(c, 0)); W.prism(L, half(1.56), g + 14.6, g + 15.9, taper=1.15, about=(c, 0))
    W.prism(st, half(1.7), g + 15.9, H['parapet'] + .9); W.prism(L, half(1.95), H['parapet'] + .9, H['parapet'] + 1.3)
    group(W, c, 1.0, H['parapet'] + 1.3, C)


def end_centre(W, c, C, holes):
    """The middle bay of an end front, drawn from the photograph of it ([end2]; widths scaled by the bay, 6.55 m, the
    heights kept to the storeys read square on in [Druitt], since that photograph looks steeply up): over the awning a great
    semicircular stained-glass window 2.0 m in radius ([Druitt] 1.8, [end2] about 0.6 of the bay) in a deep arch of two
    moulded orders (to 2.85 m, nearly the bay between its piers), its crown just under the carved shelf with stops at the
    springing, carved spandrels, and a carved shelf over it; then four round-headed lights in two pairs, a colonnette in each
    pair and a cluster between them, each pair under a relieving arch with an oculus. (The carved frieze panel and the
    cornice breaking forward over it are drawn by front().)"""
    L = C['light']; sp, r = 6.4, 2.0
    win = union_all([rect(c - r, H['ground'] + .15, c + r, sp), Point(c, sp).buffer(r, 10).intersection(rect(c - r, sp, c + r, sp + r))])
    holes.append(win); W.relief(C['stained'], win, -.35, -.5)
    for r0, r1, d in ((r + .1, 2.45, .15), (2.45, 2.85, .32)): W.relief(L, half_ring(c, sp, r0, r1, 12), d, -.1)    # the orders
    for s in (-1, 1): W.box(L, *sorted((c + s * (r - .15), c + s * 2.95)), sp - .45, sp, -.1, .45)                # the stops
    for rr in (.75, 1.4): W.relief(L, half_ring(c, sp, rr, rr + .15, 8), -.2, -.4)                            # leading: rings,
    for a in np.linspace(0, np.pi, 7)[1:-1]: L.beam(W.P(c + .75 * math.cos(a), sp + .75 * math.sin(a), -.3), W.P(c + r * math.cos(a), sp + r * math.sin(a), -.3), W.N, .15, .2)
    L.beam(W.P(c - r, sp, -.3), W.P(c + r, sp, -.3), W.N, .18, .2)                                            # spokes, a transom
    for s in (-1, 1): W.relief(L, rect(min(c + s * .8, c + s * 2.8), sp + 1.6, max(c + s * .8, c + s * 2.8), 9.75).difference(Point(c, sp).buffer(2.92, 12)), .12, -.1)
    W.box(L, c - 2.95, c + 2.95, 9.75, 10.3, 0, .26); W.box(L, c - 3.1, c + 3.1, 10.3, H['w2'][0] - .05, 0, .5)   # the shelf
    for s in (-1, 1):                              # the two pairs of lights, standing on the shelf
        m = c + s * 1.38
        for x in (m - .45, m + .45): holes.append(arched(x - .35, x + .35, H['w2'][0] - .05, SPRING2, 4))
        W.box(L, m - .1, m + .1, H['w2'][0] - .05, SPRING2 + .1, 0, .26)
        W.relief(L, half_ring(m, SPRING2, 1.0, 1.3, 6), .3, -.1)
        holes.append(Polygon([(m + .22 * math.cos(a), SPRING2 + .7 + .22 * math.sin(a)) for a in np.arange(6) * math.pi / 3]))
    W.box(L, c - .3, c + .3, H['w2'][0] - .05, SPRING2 + .2, 0, .36)


def group(W, c, d, w, C):
    """The marble allegorical group on its pedestal ([George]): judged against the pedestal's drum, about 5 m tall and
    3.2 m wide, a standing figure with a raised arm between two seated ones on a rocky base: masses only, a head on each."""
    m = C['marble']; z = Z0 + w
    W.box(m, c - 1.6, c + 1.6, w, w + .7, d - 1.4, d + .5)                                                     # the base
    x, y, _ = W.P(c, 0, d - .5); revolve(m, x, y, [(.85, z + .7), (.7, z + 2.2), (.55, z + 3.4), (.3, z + 3.75)], 6); sphere(m, x, y, z + 4.05, .32, 6, 3)
    m.beam(np.array([x, y, z + 3.4]), np.array([x, y, z + 5.0]) + W.U * .5, W.N, .25, .25)                     # the raised arm
    for s in (-1, 1):
        W.box(m, *sorted((c + s * .45, c + s * 1.55)), w + .7, w + 1.6, d - .7, d + .45)                        # a seated figure's lap
        x, y, _ = W.P(c + s * 1.05, 0, d - .35); revolve(m, x, y, [(.55, z + 1.6), (.45, z + 2.5), (.22, z + 2.7)], 6); sphere(m, x, y, z + 2.95, .27, 6, 3)


def revolve_on(W, m, us, w0, w1, r, d=None):
    """Round columns standing in front of a wall (or at depth d) at u = us, from w0 to w1, with a base and a capital."""
    for u in us:
        x, y, _ = W.P(u, 0, r + .05 if d is None else d)
        revolve(m, x, y, [(r + .15, Z0 + w0), (r + .15, Z0 + w0 + .4), (r, Z0 + w0 + .5), (r, Z0 + w1 - .6), (r + .2, Z0 + w1 - .1), (r + .2, Z0 + w1)], 8)


def attic(p, name, W, length, bays, C):
    """The end pavilions' top storey, set back 0.4 m behind the main front: arched windows, a band of small blind arches,
    a cornice and a parapet; glass and shadow on sheets behind it, as on the fronts."""
    A = W.moved(d=-.4); holes = []
    if name in ('druitt', 'market'): lo, hi = 1.0, length - 1.0
    elif name == 'george': lo, hi = .4, None
    else: lo, hi = None, length - .4
    spans = []
    for u0, u1, kind, n in bays:
        if not kind.startswith('p'): continue
        xs, ww = window_us(u0, u1, max(n, 2), .95, .5)
        for x in xs: holes.append(arched(x - ww / 2, x + ww / 2, H['attic'][0], H['attic'][1]))
        if kind in ('pava', 'pentry'):           # clustered columns between the lights ([end2])
            for x0, x1 in zip(xs, xs[1:]): A.box(C['light'], (x0 + x1) / 2 - .17, (x0 + x1) / 2 + .17, H['attic'][0] - .2, H['attic'][1] + .2, 0, .25)
        if kind == 'pava':                       # a relieving arch with an oculus over the pair
            A.relief(C['light'], half_ring((u0 + u1) / 2, H['attic'][1] - .2, 1.55, 1.9, 6), .2, -.1)
            holes.append(Polygon([((u0 + u1) / 2 + .25 * math.cos(a), H['attic'][1] + .75 + .25 * math.sin(a)) for a in np.arange(6) * math.pi / 3]))
        holes.append(rect(u0 + .7, 24.65, u1 - .7, 25.25))
        for x in np.linspace(u0 + .7, u1 - .7, max(3, int((u1 - u0) / 1.5)) + 1)[1:-1]: A.box(C['light'], x - .12, x + .12, 24.65, 25.25, -.3, -.05)
        spans.append((u0, u1))
    groups = []                                    # the pavilions' runs of bays along this front
    for u0, u1 in spans:
        if groups and abs(groups[-1][1] - u0) < .01: groups[-1][1] = u1
        else: groups.append([u0, u1])
    for g0, g1 in groups:
        a, b = max(g0, lo if lo is not None else g0), min(g1, hi if hi is not None else g1)
        if name in ('george', 'york') and g0 < .1: a = .4
        if name in ('george', 'york') and g1 > length - .1: b = length - .4
        A.relief(C['stone'], rect(a, H['cornice'] - .05, b, H['attic_top']).difference(union_all(holes)), 0, -DEPTH)
        pa, pb = (a + (.7 if a < .5 else 0), b - (.7 if b > length - .5 else 0)) if name in ('george', 'york') else (a, b)
        A.box(C['glass'], pa, pb, H['cornice'] - .05, 24.5, *PLATE); A.box(C['recess'], pa, pb, 24.5, 25.4, *PLATE)
        for w0, w1, d in ((H['attic'][0] - .4, H['attic'][0] - .1, .18), (24.25, 24.5, .15), (25.5, 25.95, .3), (25.95, 26.15, .5)):
            e = d if name in ('george', 'york') else 0
            A.box(C['light'], a - (e if a < .5 else 0), b + (e if b > length - .5 else 0), w0, w1, -DEPTH + .15, d)
        A.box(C['light'], a, b, H['attic_top'], H['attic_top'] + .2, -DEPTH - .1, .12)


def turret(C, x, y, lantern):
    """A round turret at a bay division of a pavilion ([Druitt], [end2]): a shaft of clustered colonnettes up the attic from
    the main cornice, three stepped corbel rings about 3.5 m above it, a drum 1.85 m across with a band, rising past the
    parapet to a flared cap; those beside an end cupola carry a little open copper lantern, the rest a low rounded stone cap.
    ([Druitt] gives the drum 2.1 m, [end2] nearer 1.5 m; the corbel starts two-thirds up the attic in both.)"""
    top = Z0 + 27.1
    revolve(C['light'], x, y, [(.42, Z0 + H['cornice'] - .1), (.42, Z0 + 22.4), (.62, Z0 + 22.6), (.62, Z0 + 22.8), (.8, Z0 + 23.0), (.8, Z0 + 23.2),
                               (.92, Z0 + 23.35), (.92, Z0 + 24.9), (1.02, Z0 + 24.95), (1.02, Z0 + 25.2), (.92, Z0 + 25.25), (.92, Z0 + 26.75),
                               (1.05, Z0 + 26.85), (1.05, top)] + ([] if lantern else [(.6, top + .45), (0, top + .62)]), 8, 0.0)
    if lantern:
        revolve(C['cupola'], x, y, [(.65, top), (.65, top + 1.1), (.82, top + 1.1), (.82, top + 1.3), (.45, top + 1.8), (.1, top + 2.05), (0, top + 2.6)], 6)


CUP = dict(end=(3.4, 2.0), dome=(3.4, 1.4), pair=(3.15, 1.4))   # cupola: dome radius (OSM: 6.6-7.0 m and 6.0-6.6 m across), drum height


def cupola(C, x, y, zb, kind):
    """A copper cupola on its drum, on a roof or a tower at zb above Z0: a near hemisphere (it rises about its radius in
    [Druitt], [Market]) in four overlapping courses of sheet, a ball and spike."""
    z = Z0 + zb; R, drum = CUP[kind]; rise = R * .98
    revolve(C['dcopper'], x, y, [(R - .3, z - .3), (R - .3, z + drum), (R + .15, z + drum + .05), (R + .15, z + drum + .35)], 10)
    zs = z + drum + .35; prof = [(R, zs)]
    for i in range(1, 4):                          # each course laps the one above it
        t = math.radians(i * 21); prof += [(R * math.cos(t) + .12, zs + rise * math.sin(t)), (R * math.cos(t), zs + rise * math.sin(t))]
    prof += [(.55, zs + rise * .99), (0, zs + rise)]
    revolve(C['cupola'], x, y, prof, 10)
    sphere(C['cupola'], x, y, zs + rise + .4, .3, 6, 3); revolve(C['cupola'], x, y, [(.1, zs + rise + .7), (0, zs + rise + 1.3)], 4)
    if kind != 'end':                              # the towers' corner pinnacles
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = x + sx * 2.95, y + sy * 2.95
                plan_prism(C['light'], sq(cx, cy, .5), z - .3, z + 1.6)
                plan_prism(C['cupola'], sq(cx, cy, .62), z + 1.6, z + 2.9, 0)                  # a copper spire, four-sided


def cupola_tower(C, x, y, zt, side):
    """The square tower a cupola stands on, over the front: an arcade of three tall arches on each face ([George]), a cornice."""
    h = TOWER / 2; z0 = Z0 + H['cornice'] - .1; top = Z0 + zt
    plan_prism(C['recess'], sq(x, y, h - .4), z0, top - .6)            # dark inside, seen through the arches
    plan_prism(C['stone'], sq(x, y, h - .4), top - .6, top)
    holes = union_all([arched(u - .5, u + .5, top - 3.6, top - 1.9, 2) for u in (-1.8, 0, 1.8)])
    for f, N in enumerate([(1, 0), (0, 1), (-1, 0), (0, -1)]):
        Wt = lwall(x + N[0] * h, y + N[1] * h, N, 0)
        Wt.relief(C['stone'], rect(-h, z0, h, top - .5).difference(holes) if N[0] != -side else rect(-h, z0, h, top - .5), 0, -.4)
        Wt.box(C['light'], -h - .1, h + .1, top - .55, top - .15, -.4, .25); Wt.box(C['light'], -h - .2, h + .2, top - .15, top + .05, -.4, .4)
        Wt.box(C['light'], -h, h, top - 3.75, top - 3.5, -.4, .12)


def great_dome(C):
    x, y = DOME_C; D = DOME; z = lambda h: Z0 + h
    # the square podium the drum rises from, between the four cupolas' towers
    plan_prism(C['stone'], [(x - 12.3, y - 11.2), (x + 12.3, y - 11.2), (x + 12.3, y + 11.2), (x - 12.3, y + 11.2)], z(H['cornice'] - .1), z(D['podium']))
    plan_prism(C['light'], [(x - 12.5, y - 11.4), (x + 12.5, y - 11.4), (x + 12.5, y + 11.4), (x - 12.5, y + 11.4)], z(D['podium']), z(D['podium'] + .3))
    # the plain drum, its string course and cornice
    r0, h0 = D['drum']; revolve(C['stone'], x, y, [(r0, z(D['podium'])), (r0, z(h0))], 40)
    revolve(C['light'], x, y, [(r0 + .15, z(24.8)), (r0 + .15, z(25.2))], 40)
    r1, h1 = D['ring']; revolve(C['light'], x, y, [(r1, z(h0)), (r1, z(h1))], 40)
    # the arcaded drum: twenty arched windows between pairs of columns, behind them a dark core
    ra, ha = D['arcade']; n = D['bays']; chord = 2 * ra * math.sin(math.pi / n)
    revolve(C['stone'], x, y, [(ra - .6, z(h1)), (ra - .6, z(ha))], 40)
    for k in range(n):
        t = 2 * math.pi * (k + .5) / n; N = (math.cos(t), math.sin(t)); Wd = lwall(x + ra * N[0], y + ra * N[1], N)
        win = arched(-.85, .85, h1 + .7, ha - 2.0, 6)
        Wd.relief(C['stone'], rect(-chord / 2, h1, chord / 2, ha).difference(win), 0, -.6)
        Wd.relief(C['glass'], win, -.3, -.45)
        Wd.relief(C['light'], half_ring(0, ha - 2.0, .85, 1.15, 8), .12, -.1)
        Wd.box(C['light'], -chord / 2, chord / 2, h1 + .4, h1 + .62, -.45, .15)
        cx, cy, _ = Wd.P(chord / 2, 0, .3)                 # a column at the bay's edge (the real ones are paired)
        revolve(C['light'], cx, cy, [(.24, z(h1 + .45)), (.17, z(h1 + .75)), (.17, z(ha - 1.0)), (.27, z(ha - .5))], 6)
    rc, hc = D['cornice']; revolve(C['light'], x, y, [(ra + .05, z(ha - .5)), (rc, z(ha - .1)), (rc, z(ha + .25)), (rc - .1, z(hc))], 40)
    revolve(C['stone'], x, y, [(rc - .1, z(hc)), (rc - .1, z(hc + .75)), (rc - .3, z(hc + .75)), (rc - .3, z(hc))], 40)   # balcony's parapet
    # the dome: stilted, then a near hemisphere; copper, with twenty-four ribs
    R, still, rise = D['shell']; zs = z(hc); prof = [(R, zs), (R, zs + still)]
    a = np.linspace(0, np.pi / 2, 11)[1:]; prof += [(R * math.cos(t), zs + still + rise * math.sin(t)) for t in a]
    revolve(C['copper'], x, y, prof, 36)
    for k in range(24):
        t = 2 * math.pi * k / 24; c, s = math.cos(t), math.sin(t); q = a[:-2:2]
        P = [np.array([x + c * (R + .08), y + s * (R + .08), zs])] + [np.array([x + c * (R + .1) * math.cos(v), y + s * (R + .1) * math.cos(v), zs + still + rise * math.sin(v)]) for v in q]
        for p0, p1 in zip(P, P[1:]): C['rib'].beam(p0, p1, np.array([-s, c, 0.]), .22, .2)
    # the lantern: a pedestal, eight pairs of columns round a dark core, an entablature, a copper cap, ball and spike
    zl = z(D['lantern']); revolve(C['copper'], x, y, [(2.7, zl - 1.5), (2.7, zl)], 16)
    revolve(C['recess'], x, y, [(1.8, zl), (1.8, z(D['lantern_top']))], 16)
    for k in range(8):
        for o in (-.13, .13):
            t = 2 * math.pi * k / 8 + o; revolve(C['copper'], x + 2.35 * math.cos(t), y + 2.35 * math.sin(t), [(.17, zl), (.17, z(D['lantern_top']))], 6)
    revolve(C['copper'], x, y, [(2.2, z(D['lantern_top'])), (2.75, z(D['lantern_top']) + .3), (2.75, z(D['lantern_top']) + .7), (2.5, z(D['lantern_top']) + .7)], 16)
    zc = z(D['lantern_top']) + .7; revolve(C['copper'], x, y, [(2.5, zc)] + [(2.5 * math.cos(t), zc + (z(D['cap']) - zc) * math.sin(t)) for t in np.linspace(0, np.pi / 2, 7)[1:]], 16)
    revolve(C['copper'], x, y, [(.35, z(D['cap']) - .1), (.35, z(D['cap']) + .5)], 8); sphere(C['copper'], x, y, z(D['cap']) + .95, .45, 10, 5)
    revolve(C['copper'], x, y, [(.12, z(D['cap']) + 1.35), (0, z(D['top']))], 6)


def roofs(C):
    """The long range's roof ([aerials]): pale grey metal flats; down the middle, broken by the dome, a raised gabled
    range over the galleries' glass vault, glazed down its George Street slope and with a row of dormers on its York Street
    slope; and a row of small pitched roofs across the George Street side."""
    h = WID / 2 - DEPTH; zr = Z0 + H['cornice']
    plan_prism(C['roof'], [(-h, PAV_S), (h, PAV_S), (h, LEN - PAV_N), (-h, LEN - PAV_N)], zr, zr + .2)
    hw, eave, ridge = 5.6, zr + 1.4, zr + 3.8
    for y0, y1 in ((PAV_S, DOME_C[1] - 11.2), (DOME_C[1] + 11.2, LEN - PAV_N)):
        Wv = lwall(0, y0, (0, -1), 0)              # u is X, -d is Y
        Wv.box(C['roof'], -hw + .4, hw - .4, zr + .1, eave, -(y1 - y0), 0)
        Wv.relief(C['roof'], Polygon([(-hw, eave), (0, eave), (0, ridge)]), 0, -(y1 - y0))
        Wv.relief(C['rglass'], Polygon([(0, eave), (hw, eave), (0, ridge)]), 0, -(y1 - y0))
        Wv.box(C['roof'], -.25, .25, ridge - .2, ridge + .1, -(y1 - y0), 0)
        k = int((y1 - y0) / 4.4)                   # the dormers, facing York Street
        for yy in y0 + (y1 - y0) * (np.arange(k) + .5) / k:
            plan_prism(C['roof'], [(-4.6, yy - .9), (-2.0, yy - .9), (-2.0, yy + .9), (-4.6, yy + .9)], eave - .2, zr + 3.0)
            plan_prism(C['glass'], [(-4.75, yy - .7), (-4.6, yy - .7), (-4.6, yy + .7), (-4.75, yy + .7)], eave + .1, zr + 2.75)
    # pitched roofs across the George Street side, one a bay, between the raised range and the parapet
    e = list(np.linspace(PAV_S, ENTRY[0], 13)) + list(np.linspace(ENTRY[1], LEN - PAV_N, 13))
    for y0, y1 in zip(e, e[1:]):
        if y1 - y0 > 7 or abs((y0 + y1) / 2 - DOME_C[1]) < 12: continue
        if any(abs((y0 + y1) / 2 - cy) < TOWER / 2 + 2 and cx > 0 for cx, cy, _, k in CUPOLAS if k == 'pair'): continue
        Wg = lwall(h - .4, 0, (1, 0), 0)
        Wg.relief(C['roof'], Polygon([(y0 + .15, zr + .2), (y1 - .15, zr + .2), ((y0 + y1) / 2, zr + 2.1)]), 0, -(h - .4 - 5.0))
    # the pavilions' flat roofs
    for y0, y1 in ((1.0, PAV_S), (LEN - PAV_N, LEN - 1.0)):
        k = WID / 2 - 1.0; plan_prism(C['roof'], [(-k, y0), (k, y0), (k, y1), (-k, y1)], Z0 + H['deck'] - .2, Z0 + H['deck'])


def qvb():
    p = Paint()
    C = dict(stone=p(QVB_STONE), light=p(QVB_STONE_LIGHT), dark=p(QVB_STONE_DARK), glass=p(WINDOW, GLASS), recess=p(DOOR, DARK),
             door=p('#2a221c', DARK), copper=p(QVB_COPPER), cupola=p(CUPOLA_COPPER), dcopper=p(COPPER_DARK), rib=p(DOME_RIB), roof=p(QVB_ROOF),
             rglass=p(ROOF_LIGHT), shadow=p(SHADOW), stained=p(STAINED, GLASS), lamp=p(LAMP, LIT), trachyte=p(TRACHYTE), awning=p(AWNING), ball=p(BALL), marble=p(MARBLE))
    # the core behind the fronts, and the pavilions' attics' cores, each clear of the glass sheets behind the fronts
    h = WID / 2 - CORE
    plan_prism(C['stone'], [(-h, CORE), (h, CORE), (h, LEN - CORE), (-h, LEN - CORE)], ZB, Z0 + H['cornice'])
    k, ka = WID / 2 - 1.0, WID / 2 - .4 - CORE
    for y0, y1 in ((.4 + CORE, PAV_S), (LEN - PAV_N, LEN - .4 - CORE)): plan_prism(C['stone'], [(-ka, y0), (ka, y0), (ka, y1), (-ka, y1)], Z0 + H['cornice'] - .1, Z0 + H['deck'] - .2)
    for Wb in (lwall(k, PAV_S, (0, 1)), lwall(-k, LEN - PAV_N, (0, -1))):   # the attics' backs, over the long range's roof
        win = union_all([arched(u - .5, u + .5, H['attic'][0], H['attic'][1], 4) for u in np.linspace(2.5, 2 * k - 2.5, 7)])
        Wb.relief(C['stone'], rect(-.6, H['cornice'] + .2, 2 * k + .6, H['attic_top']).difference(win), .3, 0); Wb.relief(C['glass'], win, .15, 0)
        for w0, w1, d in ((H['attic'][0] - .4, H['attic'][0] - .1, .45), (25.5, 25.95, .55), (25.95, 26.15, .7)): Wb.box(C['light'], -.45, 2 * k + .45, w0, w1, .15, d)
        Wb.box(C['light'], -.6, 2 * k + .6, H['attic_top'], H['attic_top'] + .2, -.1, .42)
    turrets = {}
    for name, W, length, bays, span, at in fronts():
        front(p, name, W, length, bays, span, at, C); attic(p, name, W, length, bays, C)
        for u0, u1, kind, n in bays:               # the turrets at the pavilions' bay divisions, each once
            if not kind.startswith('p'): continue
            for e in (u0, u1):
                if e < .1 or e > length - .1:
                    if name in ('george', 'york'): continue                 # corners: drawn once, from the end fronts
                    x, y, _ = W.P(.15 if e < .1 else length - .15, 0, -.15)
                else: x, y, _ = W.P(e, 0, .3)                 # corbelled well out: clear of the attic's back
                turrets.setdefault((round(x, 1), round(y, 1)), (x, y))
    ends = [(cx, cy) for cx, cy, _, kd in CUPOLAS if kd == 'end']
    for x, y in turrets.values(): turret(C, x, y, min(math.hypot(x - cx, y - cy) for cx, cy in ends) < 5.5)
    for x, y, zb, kind in CUPOLAS:
        if kind != 'end': cupola_tower(C, x, y, zb, np.sign(x))
        cupola(C, x, y, zb, kind)
    great_dome(C); roofs(C)
    return warp(p.models('Queen Victoria Building'))


def warp(pieces):
    """From the building's own frame to the city's: bilinear between the footprint's four corners."""
    sw, se, nw, ne = (np.array([float(v) for v in fwd(*CORNERS[k])]) for k in ('sw', 'se', 'nw', 'ne'))
    out = []
    for name, kind, V, F, style, tint, col in pieces:
        u = (V[:, 0] / WID + .5)[:, None]; v = (V[:, 1] / LEN)[:, None]
        xy = (1 - u) * (1 - v) * sw + u * (1 - v) * se + (1 - u) * v * nw + u * v * ne
        out.append((name, kind, np.column_stack([xy, V[:, 2]]), F, style, tint, col))
    return out
