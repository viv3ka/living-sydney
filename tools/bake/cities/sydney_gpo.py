"""The General Post Office, No. 1 Martin Place (James Barnet, Colonial Architect: George Street wing 1866-74, Pitt Street
wing 1881-87, clock tower 1891; Walter Liberty Vernon's attics and mansards c. 1898-1910; hotel and atrium 1996-99):
hand-built as painted pieces (cities/painted.py) in the shared sandstone palette's manner (cities/heritage.py).

What it is, from the outside: a sandstone palazzo filling the block between George Street (west), Martin Place (north) and
Pitt Street (east), 105 m long and 35 m deep. Its Martin Place front is the long one: along the pavement a colonnade of
polished grey granite columns on granite pedestals carries round arches with carved keystone heads; over it two storeys,
the first with each bay's pair of round-headed windows under a relieving arch with an oculus, the second with paired
round-headed windows; a frieze of small windows between console brackets and a deep cornice; then a balustrade before a
set-back attic storey and a pitched metal roof. The colonnade is broken in the middle by the central pavilion, three
bays of rusticated piers round the main entrance (a great arch under a segmental hood with the royal arms, the marble group
of Queen Victoria in a niche over it), rising an attic storey past the cornice to a pediment; from behind it rises the
campanile: a plain shaft, three open stages of columns, the clock stage with a dial on each face, a small attic with
oculi, an octagonal colonnaded belvedere, a glazed round lantern and a pale copper bell-dome with its finial. At each end
of the Martin Place front a corner pavilion of rusticated stone, two bays wide, carries Vernon's attic with big arched
windows and a steep slate mansard with pedimented dormers. The George Street front (seven bays) has engaged granite columns
through all three storeys, a great arched window in each bay of the first floor and paired windows in the second, Vernon's
attic of oculi with the George Street clock projecting from it, and a slate mansard with stone dormers. The Pitt Street
front is drawn as the George Street one's mirror (see below). Behind the three ranges the old courtyard is the hotel's
atrium under a flat steel and glass roof; south of it, outside the GPO's footprint, stand the 1990s hotel and office
towers, which are not modelled.

Sources
  OpenStreetMap (read 2026-12 through the API's map call; Overpass was down): the footprint, way 282238525 ("Sydney General
    Post Office"), with the strip at its Pitt Street end mapped separately as way 448339172 ("Australian Prudential
    Regulation Authority", 1 Martin Place, "entrance from Pitt St.", 5 levels), which is the Pitt Street end of the same
    building, so both are covered; and the clock tower, building:part 544415841 (8.5 by 8.35 m, its front on the façade
    line, its middle 52.3 m from the George Street corner). CORNERS below are the four corners of the two ways together: 104.8
    m along Martin Place, 34.9 m deep, square to within half a degree.
  NSW 5 m elevation model (bare earth, m AHD): Martin Place falls from 15.6 at George Street to 15.0 at Pitt Street (15.3 at
    the tower); George Street rises to 16.0 at the footprint's south end, Pitt Street to 15.7.
  NSW orthophoto (maps.six.nsw.gov.au, NSW_Imagery): the plan of the roofs: the Martin Place range 12.5 m deep under a
    pitched roof; the George and Pitt Street ranges 18 m deep; hipped roofs on the two corner pavilions; the atrium's glass
    roof, on a square grid of about 2.6 m, filling the rest to the footprint's south edge.
  State Library of NSW ("Sydney's tallest buildings") and Sydney Open: the clock tower 73 m high when finished in 1891.
  Wikipedia, "General Post Office, Sydney", and the State Heritage Register text it follows: the stages and dates; Sydney
    sandstone from Pyrmont; polished granite columns from Moruya; twenty-four carved heads on the colonnade's arches;
    Vernon's French mansard additions and the two bays added to George Street c. 1898; the atrium's long-span steel and glass
    roof (1999). A blog on the George Street clock gives its dials as 6 ft (1.8 m).
  Photographs on Wikimedia Commons, named below by the tag in brackets: [front] "No.1 Martin Place, former General Post
    Office, Sydney, 2022, 04" (the central pavilion and tower square on); [cenotaph] "General Post Office Sydney 2024 2" (the
    whole Martin Place front, fisheye); [west] "(1)Sydney GPO-98" and [corner] "General Post Office, Sydney" (the George
    Street end and its corner pavilion); [east] "Sydney Buildings 14 (30669193622)" (the front from the Pitt Street end);
    [1891] "General Post Office Sydney NSW, side view from George Street (8721378499)" (the George Street front and the
    tower nearly square on, before Vernon's attic); [George] "GPO Sydney west side 001", "General Post Office, Sydney, from
    Barrack Street", "Sydney (AU), George Street, General Post Office -- 2019 -- 3576"; [top] "Clock Tower of the Sydney
    General Post Office (30697726831)" (the tower's upper stages side on); [colonnade] "No1 Martin Place corner",
    "Sydney (16449734899)". Colours were sampled from them and from the orthophoto.

What is measured and what is read off photographs
  Published: the tower's 73 m (taken here from Martin Place at the tower, 15.3 m AHD, to the top of its finial: 88.3 m AHD).
    Footprint and ground: from OpenStreetMap and the elevation model, to about 0.5 m.
  Counted off photographs: the Martin Place arcade has 25 arches: the entrance, one each side of it in the central pavilion,
    nine colonnade bays each side ("nine bays to each section of the arcading", State Library) and two in each corner
    pavilion; that gives the twenty-four arches with heads, the entrance carrying the royal arms instead. The George Street
    front has seven bays: a rusticated end bay at each end of Barnet's original five ([1891]) and Vernon's two at the south.
  Read off photographs, to about half a metre: the storey heights, from [1891] scaled by the George Street front's original
    five bays (about 29 m of today's 34.9 m: 32 px a metre) and checked against people at the colonnade (1.7 m) in
    [George] and the George Street clock's 1.8 m dial: the colonnade's arches springing 6 m above its floor, the first floor
    10 m up, the second 17 m, the main cornice 25.8 m above George Street (41.6 m AHD); Vernon's attic 5.4 m more. The
    tower's stages are scaled in [1891] by its 8.5 m width (OSM) and hung from its published 73 m: the three open stages 5 m
    each from 31 m, the clock stage to 52.7 m (dials 5 m across, centred 49.7 m up), then the small attic, the belvedere to
    60.4 m, the lantern from 62.3 m and the dome from 65.3 m. Bay widths: the central pavilion 17.5 m (against the tower in
    [front]), the corner pavilions' bays 4.7 m and their corner piers 1.5 m, which leaves 3.64 m for each colonnade bay.
  Estimated, with nothing better than a judgement: the colonnade's depth (4 m: Wikipedia has it widening the old lane by
    3 m), the set-back attic's height and the pitch of the Martin Place roof, the corner pavilions' mansards (their plan
    from the orthophoto, their height from [corner]), the atrium roof's height (just above the Martin Place range's cornice,
    from the aerial's shadows), and the colonnade floor's level (16.2 m AHD: four to eight steps up from Martin Place).
  The Pitt Street front: no photograph of it was to be had (Commons' search was down, and its categories hold none); the
    orthophoto shows the Pitt Street range with the same depth, mansard and corner pavilion as George Street's, and the
    written sources give it an arcade at street level with carved figures in its spandrels (Tomaso Sani, 1883), so it is
    drawn as the George Street front's mirror without the clock. Barnet's signed elevation to Pitt Street (1881) is in the
    National Archives of Australia and was not consulted. This is the least certain part of the model.
Simplified: all carving (keystone heads, spandrels, capitals and the royal arms are blocks); the balustrades are solid
parapets; the banded rustication of the pavilions is drawn in courses of 0.9 m (the real ones are nearer 0.6 m); the George Street clock's sculpture is a block; window panes are not cut one by one: a sheet of glass stands
behind each front, clear of it, seen at the back of every opening's reveal. The colonnade's vaults are a flat soffit.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.plan import flight
from cities.heritage import WINDOW, DOOR, SLATE, LEAD

# ---- where it stands: the corners of OSM ways 282238525 and 448339172 together, (lon, lat)
CORNERS = dict(sw=(151.2071574, -33.8679142), se=(151.2082828, -33.8680182),    # George St / south edge, Pitt St / south edge
               nw=(151.2071993, -33.8676015), ne=(151.2083248, -33.8677055))    # George St / Martin Pl, Pitt St / Martin Pl
# The model is built in the building's own frame: X along Martin Place (0 at George Street, + toward Pitt Street), Y across it
# (0 at the footprint's south edge, + toward Martin Place), z metres AHD; warp() maps X = 0..L, Y = 0..D bilinearly onto the
# corners above.
L, D = 104.8, 34.9
GROUND_MARTIN = [(0, 15.6), (52.4, 15.3), (104.8, 15.0)]     # (X, m AHD) along Martin Place: the NSW 5 m elevation model
GROUND_GEORGE = [(0, 16.0), (D, 15.6)]                        # (Y, m AHD)
GROUND_PITT = [(0, 15.7), (D / 2, 15.3), (D, 15.0)]
ZB = 12.4                     # every wall goes down to here, 2.6 m below the lowest ground (Martin Place at Pitt Street)
Z0 = 16.2                     # the colonnade's and ground floor's level (estimated: four steps up at George Street, eight at Pitt)
# heights, m AHD (read off [1891] and [George]; see the header)
H = dict(spring=22.2,         # the arcade's arches spring (6 m above the floor)
         string1=26.0,        # the string course over the arcade: the first floor
         w1=(27.2, 30.0),     # first-floor windows: sill and springing
         string2=33.1,        # the second floor
         w2=(33.7, 36.25),    # second-floor windows
         frieze=(38.8, 40.2), # the frieze with its small windows, under the cornice
         cornice=41.6,        # the top of the main cornice
         attic=45.0,          # Martin Place: the set-back attic's top
         ridge=48.4,          # Martin Place: the pitched roof's ridge
         vattic=47.0,         # Vernon's attic (George and Pitt Streets, the corner pavilions): its top
         mansard=51.0,        # the George and Pitt Street mansards' deck
         cmansard=53.0,       # the corner pavilions' mansards
         pav=46.0, pediment=48.8)                     # the central pavilion's attic and the apex of its pediment
MARTIN_DEPTH, SIDE_DEPTH = 12.5, 18.0                 # the ranges' depths (orthophoto)
LOGGIA = 4.65                 # the colonnade's back wall, behind the Martin Place front (estimated)
CORNER_DEEP = 8.5             # the corner pavilions' depth along George and Pitt Streets (their mansards: orthophoto)
# the Martin Place front's bays, from Pitt Street (u = L - X; the front is symmetric): (width, kind)
B_COL = (L - 2 * 10.9 - 17.5) / 18                    # a colonnade bay: 3.64 m
MARTIN_BAYS = [(1.5, 'pier'), (4.7, 'cp'), (4.7, 'cp')] + [(B_COL, 'col')] * 9 + [(4.95, 'ps'), (7.6, 'ent'), (4.95, 'ps')] + \
              [(B_COL, 'col')] * 9 + [(4.7, 'cp'), (4.7, 'cp'), (1.5, 'pier')]
# George Street's bays from Martin Place (u = D - Y): Barnet's five (end, three columned, end) and Vernon's two
SIDE_BAYS = [(5.9, 'end'), (4.5, 'eng'), (4.5, 'eng'), (4.5, 'eng'), (5.9, 'end'), (4.8, 'eng'), (4.8, 'eng')]
CLOCK_U = 5.9 + 1.5 * 4.5     # the George Street clock: over the middle of Barnet's front
# the clock tower: plan (OSM 544415841, set 1.2 m behind the façade where it rises behind the pediment), and its stages (m AHD)
TOWER = dict(x=52.4, y=D - 5.4, half=4.2)
STAGE = dict(loggia=(46.3, 51.3, 56.3, 61.3), clock=(61.3, 68.0), dial=(65.0, 2.5), attic=(68.0, 71.4), belvedere=(71.4, 75.6),
             lantern=(77.6, 80.6), dome=80.6, top=88.3)

GPO_STONE = '#c4966a'         # the GPO's sandstone in the sun ([west], [front]: #b58d66 in half shade): warm, like the QVB's
GPO_LIGHT = '#d4aa7e'         # mouldings, cornices, columns' capitals, the tower's dressings
GPO_DARK = '#a47a55'          # plinths, the colonnade's soffit and back wall
GRANITE = '#a3a49f'           # the polished Moruya granite columns ([west]: #aaaba6)
GRANITE_LIGHT = '#c3c3bb'     # their pedestals and the steps, paler and matt
MARBLE = '#ece8df'            # the Queen Victoria group
COPPER = '#9cbfa8'            # the tower's dome: pale verdigris ([top]: #b7cebb in full sun)
ROOF = '#857b6e'              # the Martin Place range's pitched roof: brown-grey metal (orthophoto: #837a6d)
DIAL = '#f1eee2'              # the clock dials, lit at night
HANDS = '#1d1d1f'
ATRIUM = '#7d919b'            # the atrium's glass roof as the orthophoto sees it (#45535c in shade, paler in sun)
FRAME = '#dfe2df'             # its white steel grid


def ground(X, Y):
    """Ground (m AHD) at a point in the building's frame: the Martin Place profile, falling to the side streets'."""
    m = np.interp(X, *zip(*GROUND_MARTIN)); g = np.interp(Y, *zip(*GROUND_GEORGE)); p = np.interp(Y, *zip(*GROUND_PITT))
    side = g + (p - g) * np.clip(X / L, 0, 1)
    return np.where(Y > D - 3, m, side)


def lwall(X, Y, N, z=0.0):
    """A Wall (cities/painted.py) in the building's frame: standing at (X, Y), facing N (a unit (X, Y) vector), w above z."""
    o = Wall.__new__(Wall); o.O = np.array([X, Y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


PLAN = lwall(0, 0, (0, -1), 0.0)    # a frame whose (u, -d) is (X, Y) and w is z AHD: for prisms drawn in plan


def plan_prism(m, ring, z0, z1, taper=1.0):
    PLAN.prism(m, [(x, -y) for x, y in ring], z0, z1, taper)


def box(m, x0, x1, y0, y1, z0, z1): plan_prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def revolve(m, cx, cy, prof, n=16, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the axis at the bottom, out and
    up and back to the axis at the top. Wound outward."""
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


def arched(u0, u1, w0, spring, k=6):
    """A round-headed opening from u0 to u1, its sill at w0 and its head springing at `spring`."""
    c, r = (u0 + u1) / 2, (u1 - u0) / 2
    return Polygon([(u0, w0), (u1, w0)] + [(c + r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, np.pi, k + 1)])


def half_ring(c, spring, r0, r1, k=10):
    a = np.linspace(0, np.pi, k + 1)
    return Polygon([(c + r1 * math.cos(t), spring + r1 * math.sin(t)) for t in a] + [(c + r0 * math.cos(t), spring + r0 * math.sin(t)) for t in a[::-1]])


def disc(c, w, r, k=16): return Polygon([(c + r * math.cos(a), w + r * math.sin(a)) for a in np.arange(k) * 2 * np.pi / k])


def bays_at(bays):
    """(u0, u1, kind) of each bay, laid end to end from u = 0."""
    out, u = [], 0.0
    for w, k in bays: out.append((u, u + w, k)); u += w
    return out


def rustic(W, m, u0, u1, w0, w1, holes, step=0.6):
    """Banded rustication on a pier or pavilion: courses `step` apart, each raised 0.1 m off the wall, with a 0.14 m joint
    between them, stopped round the openings."""
    bands = union_all([rect(u0, w, u1, min(w + step - .16, w1)) for w in np.arange(w0, w1 - .2, step)])
    W.relief(m, bands.difference(holes.buffer(.2, join_style=2).simplify(.03)), .1, -.05)


DEPTH = 0.6                          # a front's thickness: the depth of every window's reveal
PLATE = (-DEPTH - .25, -DEPTH - .1)  # the glass sheet behind a front: (back, front) in the front's d
CORE = DEPTH + .35                   # the core stands this far behind a front, clear of the sheet
COURSES = [(H['string1'] - .4, H['string1'], .35), (H['w1'][0] - .3, H['w1'][0], .15), (H['string2'] - .45, H['string2'], .35),
           (H['w2'][0] - .3, H['w2'][0], .15), (H['frieze'][0] - .3, H['frieze'][0], .3),
           (H['frieze'][1], H['frieze'][1] + .4, .55), (H['frieze'][1] + .4, H['cornice'] - .4, .95), (H['cornice'] - .4, H['cornice'], 1.3)]


def granite_column(C, W, u, d, w0, w1, r, ped=1.3, n=8):
    """A polished granite column at u, its axis d out from the wall: a square pedestal, the shaft with its base moulding, a
    sandstone capital (a block: its carving is not drawn) and abacus."""
    x, y, _ = W.P(u, 0, d); sq = lambda q: [(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)]
    if ped: plan_prism(C['glight'], sq(r + .28), w0, w0 + ped)
    revolve(C['granite'], x, y, [(r + .1, w0 + ped - .02), (r + .1, w0 + ped + .15), (r, w0 + ped + .3), (r, w1 - .5)], n, math.pi / n)
    plan_prism(C['light'], sq(r + .08), w1 - .52, w1 - .16, 1.35)
    plan_prism(C['light'], sq(r + .25), w1 - .16, w1)


def cornice(C, W, u0, u1, ret0=False, ret1=False, top=H['cornice']):
    """The string courses, the frieze's architrave and the main cornice along a front, returned round a corner where asked."""
    for w0, w1, d in COURSES:
        if top != H['cornice']: w0, w1 = w0 + top - H['cornice'], w1 + top - H['cornice']
        W.box(C['light'] if d >= .3 else C['stone'], u0 - (d if ret0 else 0), u1 + (d if ret1 else 0), w0, w1, -DEPTH + .15, d)


def brackets(C, W, u0, u1, skip=()):
    """The console brackets under the cornice, about 1.25 m apart, clear of the frieze's windows."""
    n = int((u1 - u0) / 1.25)
    for u in np.linspace(u0 + .4, u1 - .4, n):
        if any(abs(u - s) < .75 for s in skip): continue
        W.box(C['light'], u - .17, u + .17, H['frieze'][0] + .35, H['frieze'][1] + .45, 0, .85)


# ------------------------------------------------------------------ Martin Place
def martin(C):
    W = lwall(L, D, (0, 1))                      # u = L - X, from the Pitt Street corner
    bays = bays_at(MARTIN_BAYS); holes, frieze_win, glass = [], [], []
    sp = H['spring']
    for i, (u0, u1, kind) in enumerate(bays):
        c = (u0 + u1) / 2; prev = bays[i - 1][2] if i else None; nxt = bays[i + 1][2] if i + 1 < len(bays) else None
        if kind == 'pier': continue
        # the arcade: every bay opens into the colonnade; the colonnade's arches spring from granite columns, the pavilions'
        # from rusticated piers; under the springing the columns stand free
        a = u0 + (.45 if prev == 'col' else .7); b = u1 - (.45 if nxt == 'col' else .7)
        if kind == 'ent': a, b = u0 + 1.0, u1 - 1.0
        r = (b - a) / 2; spk = sp if kind != 'ent' else sp - .2
        holes.append(arched(a, b, Z0, spk, 10 if kind == 'ent' else 7))
        if kind == 'col':
            if prev == 'col': holes.append(rect(u0 - .5, Z0, u0 + .5, sp - .01))
        W.relief(C['light'], half_ring(c, spk, r, r + .32, 8 if kind != "ent" else 12), .2, -.1)                                   # archivolt
        W.box(C['light'], c - .32, c + .32, spk + r - .15, spk + r + .75, -.1, .32)                         # keystone with its head
        if kind != 'ent': W.box(C['glight'], c - .22, c + .22, spk + r + .25, spk + r + .7, .3, .48)
        if kind == 'col' and prev == 'col': granite_column(C, W, u0, -.3, Z0, sp, .36)
        # first floor
        if kind == 'ent': pass                   # the niche with the Queen: central()
        elif kind == 'col':
            for s in (-1, 1): holes.append(arched(c + s * .65 - .475, c + s * .65 + .475, H['w1'][0], H['w1'][1], 5))
            W.relief(C['light'], half_ring(c, H["w1"][1], 1.4, 1.68, 8), .2, -.1)       # the relieving arch, its oculus
            holes.append(disc(c, H['w1'][1] + .95, .25, 8))
            for s in (-1, 1): W.box(C['light'], c + s * .65 - .62, c + s * .65 + .62, H['w1'][1] - .12, H['w1'][1] + .05, -.1, .2)
        else:
            holes.append(arched(c - .65, c + .65, H['w1'][0], H['w1'][1] + .2, 5))
            W.relief(C['light'], Polygon([(c - 1.05, H['w1'][1] + 1.0), (c + 1.05, H['w1'][1] + 1.0), (c, H['w1'][1] + 1.65)]), .22, -.1)
            W.box(C['light'], c - 1.05, c + 1.05, H['w1'][1] + .85, H['w1'][1] + 1.0, -.1, .25)
            for s in (-1, 1): W.box(C['light'], c + s * .82 - .14, c + s * .82 + .14, H['w1'][0], H['w1'][1] + .85, -.1, .2)
        # second floor
        if kind in ('col', 'ent'):
            for s in (-1, 1):
                x = c + s * .6; holes.append(arched(x - .425, x + .425, H['w2'][0], H['w2'][1], 5))
                W.relief(C['light'], half_ring(x, H['w2'][1], .425, .62, 6), .12, -.1)
        else:
            holes.append(arched(c - .6, c + .6, H['w2'][0], H['w2'][1], 5))
            W.relief(C['light'], half_ring(c, H['w2'][1], .6, .85, 6), .2, -.1)
        # the frieze's small windows
        for x in ([c] if kind in ('col',) else [c - 1.0, c + 1.0] if kind != 'pier' else []):
            holes.append(rect(x - .42, H['frieze'][0] + .3, x + .42, H['frieze'][1] - .35)); frieze_win.append(x)
    holes_u = union_all(holes)
    # the wall, ground to cornice (and the pavilions' attics above it)
    W.relief(C['stone'], rect(0, ZB, L, H['cornice'] - .05).difference(holes_u), 0, -DEPTH)
    for u0, u1, kind in bays:                    # rustication on the pavilions and the corner piers, up to the second floor's top
        if kind in ('pier', 'cp', 'ps', 'ent'):
            rustic(W, C['stone'], u0 + (.0 if kind == 'pier' else .05), u1 - .05, Z0 + .3, H['frieze'][0] - .4, holes_u, .9)
    # the central pavilion's piers stand forward of the front ([front])
    for e in [bays[i][0] for i in range(len(bays)) if bays[i][2] in ('ps', 'ent')] + [bays[14][1]]:
        W.box(C['stone'], e - .55, e + .55, Z0 - .3, H['frieze'][0] - .3, 0, .28)
    cornice(C, W, 0, L, True, True)
    brackets(C, W, 0, L, frieze_win)
    # behind the front: glass over the ground storey's string, the colonnade's back wall, soffit and floor below it
    W.box(C['glass'], .85, L - .85, H['string1'], H['frieze'][1] - .1, *PLATE)
    W.box(C['dark'], .6, L - .6, ZB, Z0, -LOGGIA - .1, -.6)                                  # the colonnade's floor (stylobate)
    W.box(C['dark'], .6, L - .6, H['spring'] + 2.95, H['string1'] + .02, -LOGGIA - .1, -.55)   # its soffit
    for u0, u1, kind in bays:                    # shopfronts and doors in the colonnade's back wall
        if kind == 'pier': continue
        c = (u0 + u1) / 2; w = (u1 - u0) / 2 - (.85 if kind != 'ent' else .9)
        W.box(C['glass'] if kind != 'ent' else C['door'], c - w, c + w, Z0, H['spring'] + (-.3 if kind != 'ent' else 2.0), -LOGGIA - .05, -LOGGIA + .16)
    # steps up from the pavement to the colonnade
    flight(C['glight'], W.P(1.5, 0, 0), W.U * (L - 3), -W.N * .45, ZB, Z0 - .4, .4, 3, to=lambda q: warp([(0, 0, np.column_stack([q, q[:, 0] * 0]), 0, 0, 0, 0)])[0][2][:, :2])
    central(C, W, bays)
    attic_martin(C, W, bays)


def central(C, W, bays):
    """The central pavilion above the cornice ([front], [cenotaph]): an attic with a triple window between single ones, its
    cornice and pediment; over the entrance, the segmental hood with the royal arms and the marble group in its niche."""
    u0, u1 = bays[12][0], bays[14][1]; c = (u0 + u1) / 2; t = H['pav']
    holes = [arched(c + s * 1.15 - .42, c + s * 1.15 + .42, H['cornice'] + .9, t - 1.35, 5) for s in (-1, 0, 1)]
    holes += [arched(x - .55, x + .55, H['cornice'] + .9, t - 1.35, 5) for x in ((bays[12][0] + bays[12][1]) / 2, (bays[14][0] + bays[14][1]) / 2)]
    hu = union_all(holes)
    W.relief(C['stone'], rect(u0, H['cornice'] - .1, u1, t - .05).difference(hu), 0, -DEPTH)
    W.box(C['glass'], u0 + .3, u1 - .3, H['cornice'] - .1, t - .3, *PLATE)
    for x in (c - .575, c + .575):
        W.box(C['light'], x - .15, x + .15, H['cornice'] + .9, t - .9, -.1, .2)
    W.box(C['light'], u0 - .2, u1 + .2, t - .5, t, -DEPTH + .15, .45); W.box(C['light'], u0 - .35, u1 + .35, t, t + .35, -DEPTH + .15, .7)
    W.relief(C['stone'], Polygon([(c - 5.2, t + .35), (c + 5.2, t + .35), (c, H['pediment'])]), 0, -DEPTH)
    W.relief(C['light'], Polygon([(c - 5.6, t + .35), (c - 5.2, t + .35), (c, H['pediment'] - .1), (c, H['pediment'] + .35)]), .45, -DEPTH + .05)
    W.relief(C['light'], Polygon([(c + 5.6, t + .35), (c, H['pediment'] + .35), (c, H['pediment'] - .1), (c + 5.2, t + .35)]), .45, -DEPTH + .05)
    for x in (u0 + .5, u1 - .5, c - 5.0, c + 5.0):          # urns and scrolls at the pediment's feet ([front])
        p = W.P(x, 0, -.2); revolve(C['light'], p[0], p[1], [(.35, t + .35), (.35, t + .7), (.22, t + .85), (.42, t + 1.3), (.15, t + 1.75), (0, t + 1.9)], 8)
    # over the entrance: the segmental hood on consoles, the arms on the arch, the niche with the Queen and two figures
    W.box(C['light'], c - 3.1, c + 3.1, H['string1'] - .45, H['string1'] + .2, -.1, 1.3)
    W.relief(C['light'], Polygon([(c + 3.1 * math.cos(a), H['string1'] + .2 + .75 * math.sin(a)) for a in np.linspace(0, np.pi, 9)]), 1.3, .4)
    W.box(C['light'], c - 1.4, c + 1.4, H['spring'] + 2.45, H['string1'] - .45, -.1, .55)          # the royal arms
    niche = arched(c - 1.2, c + 1.2, H['w1'][0] - .2, H['w1'][1] + .4, 8)
    W.relief(C['door'], niche, -.6, -.9)                                                              # its dark back
    W.relief(C['stone'], niche.buffer(.6, 2).difference(niche).intersection(rect(c - 3, 0, c + 3, 60)), .05, -DEPTH)  # (the wall round it)
    for s in (-1, 1): granite_column(C, W, c + s * 1.6, .35, H['w1'][0] - .2, H['w1'][1] + 1.3, .2, .6)
    W.box(C['light'], c - 2.0, c + 2.0, H['w1'][1] + 1.3, H['w1'][1] + 1.6, -.1, .7)
    W.relief(C['light'], Polygon([(c - 2.1, H['w1'][1] + 1.6), (c + 2.1, H['w1'][1] + 1.6), (c, H['w1'][1] + 2.6)]), .7, -.1)
    m = C['marble']; x, y, _ = W.P(c, 0, -.3)
    revolve(m, x, y, [(.7, H['w1'][0] - .2), (.7, H['w1'][0] + .5), (.55, H['w1'][0] + 1.6), (.4, H['w1'][0] + 2.3), (.2, H['w1'][0] + 2.45)], 8)
    revolve(m, x, y, [(.2, H['w1'][0] + 2.4), (.24, H['w1'][0] + 2.62), (.15, H['w1'][0] + 2.85), (0, H['w1'][0] + 2.9)], 6)
    for s in (-1, 1):                                                                                 # the reclining figures
        W.box(m, *sorted((c + s * .6, c + s * 2.2)), H['string1'] + .55, H['string1'] + 1.05, .4, 1.2)
        p = W.P(c + s * .9, 0, .8); revolve(m, p[0], p[1], [(.3, H['string1'] + 1.0), (.25, H['string1'] + 1.7), (.18, H['string1'] + 2.0), (0, H['string1'] + 2.1)], 6)


def attic_martin(C, W, bays):
    """Over the colonnade bays, a solid balustrade on the cornice and, 2.2 m behind it, the attic storey with a small window
    a bay, its cornice and the pitched roof ([west], [east], [front])."""
    for a, b in ((bays[3][0], bays[11][1]), (bays[15][0], bays[23][1])):
        W.box(C['stone'], a, b, H['cornice'] - .05, H['cornice'] + 1.0, -.5, -.05)
        W.box(C['light'], a, b, H['cornice'] + 1.0, H['cornice'] + 1.2, -.55, 0)
        for e in np.arange(a, b + .01, B_COL):
            W.box(C['light'], e - .3, e + .3, H['cornice'] - .05, H['cornice'] + 1.3, -.42, .03)
        A = W.moved(d=-2.2)
        win = union_all([rect(x - .45, H['cornice'] + 1.0, x + .45, H['cornice'] + 2.3) for x in np.arange(a + B_COL / 2, b, B_COL)])
        A.relief(C['stone'], rect(a, H['cornice'] - .1, b, H['attic']).difference(win), 0, -DEPTH)
        A.box(C['glass'], a + .1, b - .1, H['cornice'], H['attic'] - .2, *PLATE)
        A.box(C['light'], a - .05, b + .05, H['attic'] - .35, H['attic'] + .12, -DEPTH + .15, .3)
        X0, X1 = L - b, L - a
        box(C['stone'], X0, X1, D - MARTIN_DEPTH, D - 2.2 - CORE, H['cornice'] - .1, H['attic'])          # its core
        R = lwall(X0, 0, (1, 0))                                                                          # u = Y, d = X - X0
        R.relief(C['roof'], Polygon([(D - MARTIN_DEPTH - .35, H['attic'] - .1), (D - 2.5, H['attic'] - .1), (D - 2.5, H['attic'] + .3),
                                     (D - 7.2, H['ridge']), (D - MARTIN_DEPTH - .35, H['attic'] + .3)]), X1 - X0, 0)


# ------------------------------------------------------------------ George and Pitt Streets
def side(C, pitt):
    """The George Street front ([1891], [George]), or its mirror on Pitt Street: seven bays of three storeys, engaged granite
    columns between the columned bays, rusticated end bays; Vernon's attic with an oculus a bay; a slate mansard with dormers.
    Bays are laid from the Martin Place corner; on Pitt Street the frame runs the other way."""
    W = lwall(L, 0, (1, 0)) if pitt else lwall(0, D, (-1, 0))          # George: u = D - Y; Pitt: u = Y
    U = (lambda u: D - u) if pitt else (lambda u: u)
    X = (lambda x: L - x) if pitt else (lambda x: x)
    bays = [(min(U(a), U(b)), max(U(a), U(b)), k, i) for i, (a, b, k) in enumerate(bays_at(SIDE_BAYS))]
    holes, plates = [], []
    for u0, u1, kind, i in bays:
        c = (u0 + u1) / 2
        if kind == 'eng':
            holes.append(arched(u0 + .75, u1 - .75, Z0, H['spring'], 7))
            holes.append(arched(c - .95, c + .95, H['w1'][0], H['w1'][1] + .55, 7))
            W.relief(C['light'], half_ring(c, H['spring'], (u1 - u0) / 2 - .75, (u1 - u0) / 2 - .45, 8), .2, -.1)
            W.box(C['light'], c - .3, c + .3, H['spring'] + (u1 - u0) / 2 - .9, H['spring'] + (u1 - u0) / 2 - .05, -.1, .32)
            W.relief(C['light'], half_ring(c, H['w1'][1] + .55, .95, 1.22, 8), .2, -.1)
            for s in (-1, 1):
                x = c + s * .55; holes.append(arched(x - .4, x + .4, H['w2'][0], H['w2'][1], 5))
            W.relief(C['light'], half_ring(c, H['w2'][1], 1.2, 1.45, 8), .2, -.1)
        else:
            if i == 0:          # the corner bay's arch opens into the end of the colonnade
                cc = U(2.6); holes.append(arched(cc - 1.35, cc + 1.35, Z0, H['spring'], 7))
                W.relief(C['light'], half_ring(cc, H['spring'], 1.35, 1.67, 8), .2, -.1)
            else:
                holes.append(arched(c - 1.3, c + 1.3, Z0, H['spring'], 7))
                W.relief(C['light'], half_ring(c, H['spring'], 1.3, 1.62, 8), .2, -.1)
            holes.append(arched(c - .65, c + .65, H['w1'][0], H['w1'][1] + .2, 5))
            W.relief(C['light'], Polygon([(c - 1.05, H['w1'][1] + 1.0), (c + 1.05, H['w1'][1] + 1.0), (c, H['w1'][1] + 1.65)]), .22, -.1)
            W.box(C['light'], c - 1.05, c + 1.05, H['w1'][1] + .85, H['w1'][1] + 1.0, -.1, .25)
            holes.append(arched(c - .6, c + .6, H['w2'][0], H['w2'][1], 5))
            W.relief(C['light'], half_ring(c, H['w2'][1], .6, .85, 6), .2, -.1)
        holes.append(rect(c - .42, H['frieze'][0] + .3, c + .42, H['frieze'][1] - .35))
    hu = union_all(holes)
    W.relief(C['stone'], rect(0, ZB, D, H['cornice'] - .05).difference(hu), 0, -DEPTH)
    for u0, u1, kind, i in bays:
        if kind == 'end': rustic(W, C['stone'], u0 + .05, u1 - .05, Z0 + .3, H['frieze'][0] - .4, hu, .9)
    # engaged granite columns, three tiers, at the edges of the columned bays
    edges = sorted({round(e, 3) for u0, u1, k, i in bays if k == 'eng' for e in (u0, u1)})
    for e in edges:
        granite_column(C, W, e, .45, Z0, H['spring'] + .3, .36, 1.2, 6)
        granite_column(C, W, e, .38, H['string1'] + .05, H['string2'] - .5, .28, .8, 6)
        granite_column(C, W, e, .34, H['string2'] + .05, H['frieze'][0] - .35, .25, .7, 6)
    cornice(C, W, 0, D, False, False)
    brackets(C, W, 0, D, [(u0 + u1) / 2 for u0, u1, k, i in bays])
    # glass behind the upper windows; doors and shop glass behind the arcade's openings (clear of the colonnade at the corner)
    lo, hi = (0, D - LOGGIA - .1) if pitt else (LOGGIA + .1, D)
    W.box(C['door'], max(lo, .85), min(hi, D - .85), ZB, H['string1'], *PLATE)
    W.box(C['glass'], .85, D - .85, H['string1'], H['frieze'][1] - .1, *PLATE)
    for k, (dz, dd) in enumerate(((.3, .4), (.6, .8))):
        W.box(C['glight'], (0 if pitt else LOGGIA), D - (LOGGIA if pitt else 0), ZB + .1 * k, Z0 - dz, -.05, dd)
    # Vernon's attic: an oculus a bay in a swagged panel; at the corner pavilion a great arched window
    a0, a1 = (0, D)
    holes = []
    for u0, u1, kind, i in bays:
        c = (u0 + u1) / 2
        if i == 0: holes.append(arched(c - .75, c + .75, H['cornice'] + .8, H['vattic'] - 2.3, 7))
        else:
            holes.append(disc(c, H['cornice'] + 2.7, .68, 12)); W.relief(C['light'], disc(c, H['cornice'] + 2.7, .95, 12).difference(disc(c, H['cornice'] + 2.7, .68, 12)), .2, -.1)
            W.box(C['light'], c - 1.4, c + 1.4, H['cornice'] + 3.75, H['cornice'] + 4.05, -.1, .18)
    W.relief(C['stone'], rect(0, H['cornice'] - .1, D, H['vattic']).difference(union_all(holes)), 0, -DEPTH)
    W.box(C['glass'], .85, D - .85, H['cornice'] - .1, H['vattic'] - .3, *PLATE)
    W.box(C['light'], -.05, D + .05, H['vattic'] - .45, H['vattic'] + .15, -DEPTH + .15, .5)
    W.box(C['stone'], 0, D, H['vattic'] + .15, H['vattic'] + .95, -.5, -.05)                      # balustrade
    W.box(C['light'], 0, D, H['vattic'] + .95, H['vattic'] + 1.15, -.55, 0)
    for u0, u1, kind, i in bays:
        for e in (u0, u1): W.box(C['light'], e - .3, e + .3, H['vattic'] + .15, H['vattic'] + 1.25, -.42, .03)
    if not pitt: george_clock(C, W)
    # cores
    xa, xb = X(CORE), X(SIDE_DEPTH)
    box(C['stone'], min(xa, xb), max(xa, xb), 0, D - LOGGIA - .05, ZB, H['string1'])
    box(C['stone'], min(xa, xb), max(xa, xb), 0, D - CORE, H['string1'], H['vattic'])
    # the mansard (orthophoto, [George]): slate rising steeply behind the balustrade to a flat deck, the corner pavilion's own
    y0, y1 = .3, D - CORNER_DEEP
    R = lwall(0, y0, (0, -1))                                                                             # u = X, -d = Y - y0
    prof = [(1.2, H['vattic'] - .05), (SIDE_DEPTH - .2, H['vattic'] - .05), (SIDE_DEPTH - .2, H['mansard'] - .4), (SIDE_DEPTH - 1.0, H['mansard']),
            (3.3, H['mansard']), (1.2, H['vattic'] + .4)]
    R.relief(C['slate'], Polygon([(X(x), z) for x, z in prof]), 0, -(y1 - y0))
    xa, xb = sorted((X(3.5), X(SIDE_DEPTH - 1.1)))
    box(C['lead'], xa, xb, y0 + .2, y1 - .2, H['mansard'] - .1, H['mansard'] + .12)                       # its flat deck
    for u0, u1, kind, i in bays:                                                                          # stone dormers, one a bay
        c = (u0 + u1) / 2; Y = (c if pitt else D - c)
        if D - Y < CORNER_DEEP + 1.2: continue
        xa, xb = X(1.5), X(3.6)
        plan_prism(C['light'], [(min(xa, xb), Y - .8), (max(xa, xb), Y - .8), (max(xa, xb), Y + .8), (min(xa, xb), Y + .8)], H['vattic'] - .1, H['vattic'] + 2.9)
        Wd = lwall(X(1.5), Y, (1, 0) if pitt else (-1, 0))
        Wd.relief(C['light'], Polygon([(-1.0, H['vattic'] + 2.9), (1.0, H['vattic'] + 2.9), (0, H['vattic'] + 3.65)]), .1, -2.1)
        Wd.box(C['glass'], -.45, .45, H['vattic'] + .9, H['vattic'] + 2.4, 0, .16)
    # the inner wall over the atrium's roof: a row of windows
    Wi = lwall(X(SIDE_DEPTH), D / 2, (-1, 0) if pitt else (1, 0))
    for v in np.arange(-D / 2 + 3, D / 2 - CORNER_DEEP - 1, 3.2): Wi.box(C['glass'], v - .5, v + .5, ATRIUM_Z + 1.2, H['vattic'] - 1.0, 0, .16)


def george_clock(C, W):
    """The George Street clock ("little brother", 1870s): a dial 1.8 m across on a carved stone bracket, projecting from the
    middle of Vernon's attic ([George])."""
    c, w = CLOCK_U, H['cornice'] + 2.5
    W.box(C['light'], c - 1.1, c + 1.1, H['cornice'] - .1, w - .6, -.1, .75)                    # the carved bracket under it
    W.relief(C['light'], disc(c, w, 1.15, 16), .9, -.1)
    W.relief(C['dial'], disc(c, w, .9, 16), 1.05, .8)
    W.box(C['hands'], c - .08, c + .08, w - .05, w + .7, 1.05, 1.22)
    W.box(C['hands'], c - .08, c + .55, w - .08, w + .08, 1.05, 1.22)


# ------------------------------------------------------------------ corner pavilions
def corner(C, pitt):
    """A corner pavilion's attic and mansard ([corner], orthophoto): Vernon's attic continues round it with a great arched
    window a bay; over the cornice a steep slate mansard on a 10 by 8.5 m plan with a pedimented dormer a bay and two
    chimneys. The Martin Place face of its attic is drawn here; the side street's is the side front's."""
    W = lwall(L, D, (0, 1)); bays = bays_at(MARTIN_BAYS)
    ub = (bays[0][0], bays[2][1]) if pitt else (bays[-3][0], bays[-1][1])
    holes = [arched((a + b) / 2 - .75, (a + b) / 2 + .75, H['cornice'] + .8, H['vattic'] - 2.3, 7) for a, b, k in (bays[1:3] if pitt else bays[-3:-1])]
    W.relief(C['stone'], rect(ub[0], H['cornice'] - .1, ub[1], H['vattic']).difference(union_all(holes)), 0, -DEPTH)
    W.box(C['glass'], ub[0] + (.85 if pitt else 0), ub[1] - (0 if pitt else .85), H['cornice'] - .1, H['vattic'] - .3, *PLATE)
    for a, b, k in (bays[1:3] if pitt else bays[-3:-1]):
        c = (a + b) / 2; W.relief(C['light'], half_ring(c, H['vattic'] - 2.3, .75, 1.0, 8), .15, -.1)
    W.box(C['light'], ub[0] - (.5 if pitt else 0), ub[1] + (0 if pitt else .5), H['vattic'] - .45, H['vattic'] + .15, -DEPTH + .15, .5)
    W.box(C['stone'], ub[0], ub[1], H['vattic'] + .15, H['vattic'] + .95, -.5, -.05)
    W.box(C['light'], ub[0], ub[1], H['vattic'] + .95, H['vattic'] + 1.15, -.55, 0)
    W.box(C['light'], (ub[1] if pitt else ub[0]) - .3, (ub[1] if pitt else ub[0]) + .3, H['vattic'] + .15, H['vattic'] + 1.25, -.42, .03)
    X = (lambda x: L - x) if pitt else (lambda x: x)
    xa, xb = sorted((X(CORE), X(10.9)))
    box(C['stone'], xa, xb, D - CORNER_DEEP, D - CORE, H['cornice'] - .1, H['vattic'])
    xa, xb = sorted((X(1.1), X(10.5)))
    plan_prism(C['slate'], [(xa, D - CORNER_DEEP + .4), (xb, D - CORNER_DEEP + .4), (xb, D - 1.1), (xa, D - 1.1)], H['vattic'] - .05, H['cmansard'], .62)
    xa, xb = sorted((X(3.5), X(8.1)))
    plan_prism(C['light'], [(xa, D - 6.2), (xb, D - 6.2), (xb, D - 3.4), (xa, D - 3.4)], H['cmansard'], H['cmansard'] + .3)   # cresting
    for a, b, k in (bays[1:3] if pitt else bays[-3:-1]):                       # dormers to Martin Place
        x = L - (a + b) / 2; Wd = lwall(x, D - 1.5, (0, 1))
        Wd.box(C['light'], -.85, .85, H['vattic'] - .1, H['vattic'] + 3.4, -2.2, 0)
        Wd.relief(C['light'], Polygon([(-1.05, H['vattic'] + 3.4), (1.05, H['vattic'] + 3.4), (0, H['vattic'] + 4.3)]), .1, -2.2)
        Wd.box(C['glass'], -.5, .5, H['vattic'] + .8, H['vattic'] + 2.9, 0, .16)
    Wd = lwall(X(1.5), D - 2.95 - .4, (1, 0) if pitt else (-1, 0))               # and to the side street
    Wd.box(C['light'], -.85, .85, H['vattic'] - .1, H['vattic'] + 3.4, -2.2, 0)
    Wd.relief(C['light'], Polygon([(-1.05, H['vattic'] + 3.4), (1.05, H['vattic'] + 3.4), (0, H['vattic'] + 4.3)]), .1, -2.2)
    Wd.box(C['glass'], -.5, .5, H['vattic'] + .8, H['vattic'] + 2.9, 0, .16)
    for x, y in ((X(2.2), D - CORNER_DEEP + 1.2), (X(9.4), D - CORNER_DEEP + 1.2)):   # chimneys
        box(C['stone'], x - .6, x + .6, y - .4, y + .4, H['vattic'], H['cmansard'] + 1.4)
        box(C['light'], x - .75, x + .75, y - .55, y + .55, H['cmansard'] + 1.4, H['cmansard'] + 1.7)


# ------------------------------------------------------------------ the clock tower
def tower(C):
    x, y, h = TOWER['x'], TOWER['y'], TOWER['half']; S = STAGE
    sq = lambda q: [(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)]
    faces = [lwall(x + h * nx, y + h * ny, (nx, ny)) for nx, ny in ((0, 1), (1, 0), (0, -1), (-1, 0))]
    plan_prism(C['stone'], sq(h), H['pav'] - .5, S['loggia'][0])
    # three open stages: corner piers, two columns a face between them, a dark core, a base course and an entablature
    for z0, z1 in zip(S['loggia'], S['loggia'][1:]):
        plan_prism(C['light'], sq(h + .15), z0, z0 + .45)
        plan_prism(C['recess'], sq(h - 1.3), z0 + .45, z1 - .8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = x + sx * (h - .75), y + sy * (h - .75)
                plan_prism(C['stone'], [(cx - .75, cy - .75), (cx + .75, cy - .75), (cx + .75, cy + .75), (cx - .75, cy + .75)], z0 + .45, z1 - .8)
        for F in faces:
            for u in (-1.05, 1.05):
                p = F.P(u, 0, -.45); revolve(C['light'], p[0], p[1], [(.3, z0 + .45), (.3, z0 + .7), (.21, z0 + .8), (.21, z1 - 1.2), (.32, z1 - .95), (.32, z1 - .8)], 6)
            F.box(C['light'], -h + 1.5, h - 1.5, z0 + .45, z0 + 1.25, -.75, -.25)           # the balustrade across the openings
        plan_prism(C['stone'], sq(h + .1), z1 - .8, z1 - .35); plan_prism(C['light'], sq(h + .4), z1 - .35, z1)
    # the clock stage: corner pilasters, a dial on each face in a moulded ring, its cornice and corner urns
    z0, z1 = S['clock']; wc, r = S['dial']
    plan_prism(C['stone'], sq(h), z0, z1 - .6)
    for F in faces:
        for s in (-1, 1): F.box(C['light'], *sorted((s * (h + .22), s * (h - .6))), z0, z1 - .6, -.1, .22)     # (wrapping the corner)
        F.relief(C['light'], disc(0, wc, r + .38, 24).difference(disc(0, wc, r, 24)), .25, -.1)
        F.relief(C['dial'], disc(0, wc, r, 24), .12, -.1)
        F.box(C['hands'], -.12, .12, wc - .2, wc + 2.0, .12, .3)                           # minute hand at the hour
        a = math.radians(30); p0 = F.P(0, wc, .3); p1 = F.P(1.35 * math.cos(a), wc + 1.35 * math.sin(a), .3)
        C['hands'].beam(p0, p1, F.N, .2, .24)                                                # hour hand at two
    plan_prism(C['light'], sq(h + .2), z1 - .6, z1 - .3); plan_prism(C['light'], sq(h + .5), z1 - .3, z1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + sx * (h - .1), y + sy * (h - .1)
            revolve(C['light'], cx, cy, [(.4, z1), (.4, z1 + .35), (.25, z1 + .5), (.45, z1 + .95), (.3, z1 + 1.3), (.1, z1 + 1.55), (0, z1 + 1.7)], 8)
    # the small attic ([top]): oculi under segmental pediments
    z0, z1 = S['attic']
    plan_prism(C['stone'], sq(h - .7), z0, z1 - .3); plan_prism(C['light'], sq(h - .5), z1 - .3, z1)
    for F in faces:
        G = F.moved(d=-.7)
        G.relief(C['recess'], disc(0, z0 + 1.3, .45, 10), .1, -.05)
        G.relief(C['light'], disc(0, z0 + 1.3, .7, 10).difference(disc(0, z0 + 1.3, .45, 10)), .18, -.05)
        G.relief(C['light'], half_ring(0, z1 - .9, 1.0, 1.35, 8), .22, -.1)
    # the belvedere: an octagon of paired columns round a dark core, on a base and under an entablature, then a parapet
    z0, z1 = S['belvedere']; oct8 = lambda R: [(x + R * math.cos(a), y + R * math.sin(a)) for a in (np.arange(8) + .5) * np.pi / 4]
    plan_prism(C['light'], oct8(3.55), z0, z0 + .35)
    plan_prism(C['recess'], oct8(2.5), z0 + .35, z1 - .7)
    for k in range(8):
        for o in (-.17, .17):
            a = k * np.pi / 4 + o; revolve(C['light'], x + 3.05 * math.cos(a), y + 3.05 * math.sin(a), [(.21, z0 + .35), (.21, z1 - .95), (.3, z1 - .7)], 6)
    plan_prism(C['light'], oct8(3.5), z1 - .7, z1 - .2); plan_prism(C['light'], oct8(3.85), z1 - .2, z1 + .2)
    plan_prism(C['stone'], oct8(3.3), z1 + .2, z1 + 1.05); plan_prism(C['light'], oct8(3.45), z1 + 1.05, z1 + 1.25)
    for k in range(8):
        a = (k + .5) * np.pi / 4; revolve(C['light'], x + 3.4 * math.cos(a), y + 3.4 * math.sin(a), [(.3, z1 + 1.25), (.25, z1 + 1.6), (.12, z1 + 1.95), (0, z1 + 2.05)], 6)
    # the lantern: glass in a copper frame; the bell-shaped copper dome with its flared eave; the crown and the spike
    z0, z1 = S['lantern']
    revolve(C['copper'], x, y, [(2.35, z0 - 1.2), (2.35, z0), (2.0, z0)], 16)
    revolve(C['glass'], x, y, [(2.0, z0 - .05), (2.0, z1 + .05)], 16)
    for k in range(8):
        a = k * np.pi / 4; p = np.array([x + 2.07 * math.cos(a), y + 2.07 * math.sin(a)])
        plan_prism(C['copper'], [tuple(p + q) for q in ((-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12))], z0, z1)
    zd = S['dome']
    revolve(C['copper'], x, y, [(2.3, z1 - .2), (2.95, zd + .05), (2.95, zd + .3), (2.55, zd + .45), (2.5, zd + 1.0), (2.35, zd + 1.7), (2.0, zd + 2.4),
                                (1.45, zd + 3.0), (.85, zd + 3.45), (.45, zd + 3.75), (.32, zd + 4.0)], 20)
    t = S['top']; revolve(C['copper'], x, y, [(.32, zd + 4.0), (.55, zd + 4.25), (.55, zd + 4.8), (.28, zd + 5.15), (.48, zd + 5.6), (.3, zd + 6.0),
                                             (.12, zd + 6.2), (.09, t), (0, t)], 8)


ATRIUM_Z = 43.0       # the atrium's glass roof (estimated: just clear of the Martin Place range's cornice and terrace)


def atrium(C):
    """The hotel's atrium roof over the old courtyard (orthophoto): flat glass on a white steel grid of about 2.6 m, between
    the three ranges and the footprint's south edge, where a stone wall closes it."""
    x0, x1, y0, y1 = SIDE_DEPTH, L - SIDE_DEPTH, .6, D - MARTIN_DEPTH
    box(C['atrium'], x0 - .1, x1 + .1, y0 - .1, y1 + .1, ATRIUM_Z - .25, ATRIUM_Z)
    for x in np.linspace(x0, x1, int((x1 - x0) / 2.6) + 1)[1:-1]: box(C['frame'], x - .11, x + .11, y0, y1, ATRIUM_Z, ATRIUM_Z + .25)
    for y in np.linspace(y0, y1, int((y1 - y0) / 2.6) + 1)[1:-1]: box(C['frame'], x0, x1, y - .11, y + .11, ATRIUM_Z + .25, ATRIUM_Z + .45)
    box(C['stone'], x0 - .2, x1 + .2, 0, y0, ZB, ATRIUM_Z + .9)                         # the south wall
    box(C['stone'], x0 - .2, x1 + .2, y1 - .1, D - LOGGIA - .05, ZB, H['string1'])          # the Martin Place range's core
    box(C['stone'], x0 - .2, x1 + .2, y1 - .1, D - CORE, H['string1'], H['cornice'] - .1)


def gpo():
    p = Paint()
    C = dict(stone=p(GPO_STONE), light=p(GPO_LIGHT), dark=p(GPO_DARK), granite=p(GRANITE), glight=p(GRANITE_LIGHT), marble=p(MARBLE),
             glass=p(WINDOW, GLASS), door=p(DOOR, DARK), recess=p('#2a221c', DARK), copper=p(COPPER), roof=p(ROOF), slate=p(SLATE), lead=p(LEAD),
             dial=p(DIAL, LIT), hands=p(HANDS, DARK), atrium=p(ATRIUM, GLASS), frame=p(FRAME))
    martin(C)
    for pitt in (False, True): side(C, pitt); corner(C, pitt)
    # the central pavilion's core and flat roof, from which the tower rises
    bays = bays_at(MARTIN_BAYS); X0, X1 = L - bays[14][1], L - bays[12][0]
    box(C['stone'], X0, X1, D - MARTIN_DEPTH, D - CORE, H['cornice'] - .1, H['pav'] - .2)
    box(C['dark'], X0 + .2, X1 - .2, D - MARTIN_DEPTH, D - .7, H['pav'] - .2, H['pav'] + .2)
    tower(C); atrium(C)
    return warp(p.models('General Post Office'))


def warp(pieces):
    """From the building's own frame to the city's: bilinear between the footprint's four corners."""
    sw, se, nw, ne = (np.array([float(v) for v in fwd(*CORNERS[k])]) for k in ('sw', 'se', 'nw', 'ne'))
    out = []
    for name, kind, V, F, style, tint, col in pieces:
        u = (V[:, 0] / L)[:, None]; v = (V[:, 1] / D)[:, None]
        xy = (1 - u) * (1 - v) * sw + u * (1 - v) * se + (1 - u) * v * nw + u * v * ne
        out.append((name, kind, np.column_stack([xy, V[:, 2]]), F, style, tint, col))
    return out
