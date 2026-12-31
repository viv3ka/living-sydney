"""The Harbour Bridge's northern cycleway ramp at Milsons Point (Patyegarang Cycleway, opened 6 January 2026; Transport for
NSW, ASPECT Studios), with what it stands against: the bridge's west parapet and stairs, and Milsons Point station's viaduct.

Sources
  Transport for NSW, Detailed design map (November 2025) and Detailed design fact sheet (April 2025): the ramp's course, the
    170 m length, 3.1 m between its edges, the 8.7 m cut from the bridge's parapet and where that piece now lies, the gap to
    the viaduct's wall (about 3 m south of the station's entry, 1.5 m north of it), the 55 steps kept.
  OpenStreetMap (22 December 2026, ODbL): the deck's centreline (way 1221288557, mapped as built), the seven piers (nodes
    tagged bridge:support=pier), the stairs, the station and its canopy, the things at the landing.
  Photographs and drawings by Transport for NSW (its project page; Bicycle NSW's article of 5 December 2024): the section, a
    shallow steel hull under a paved deck; the bronze hoops leaning out, their handrail and raking posts; the two eels and the
    eyes between them in four colours of stone; the fluted concrete piers.

Not published, so worked out or read off photographs
  Levels. The bridge's cycleway where the ramp meets it is put at 43.6 m: 55 steps up from the forecourt (34.7 m on the
    State's ground model, 0.16 m a step) give 43.5, and a fall of 1 in 38 from the pylons' 53 m deck gives the same. From
    there the ramp falls evenly, 1 in 52, to the ground as drawn at its foot.
  The hull's depth (1.05 m), the hoops' height (1.4 m) and spacing, the piers' girth (1.0 m), the eels' length.
  The drawn ground is smoother than the real one (31 m cells) and stands about 2.5 m high at the forecourt, so the piers, the
    wall and the stairs are that much shorter than they are; the stairs have fewer, taller steps for the same reason.
"""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import substring
from geo import fwd
from cities.painted import Paint, PAINT, LIT, DARK, ellipse
from cities.plan import flight, snap

RAMP_WAY, STAIRS_WAY = 1221288557, 153296507
RAMP = [(151.212113, -33.846807), (151.212095, -33.846813), (151.212075, -33.846817), (151.212059, -33.846817), (151.212048, -33.846813), (151.212035, -33.846804),
        (151.212022, -33.846787), (151.211983, -33.846704), (151.211944, -33.84662), (151.211867, -33.846454), (151.211826, -33.846357), (151.211786, -33.846261),
        (151.211753, -33.846181), (151.211721, -33.8461), (151.211698, -33.846071), (151.211661, -33.846033), (151.211639, -33.846007), (151.211625, -33.845973),
        (151.211618, -33.845945), (151.211617, -33.845914), (151.211622, -33.845879), (151.21162, -33.845842), (151.211609, -33.845807), (151.211583, -33.845733),
        (151.211557, -33.845658), (151.211521, -33.845552), (151.211475, -33.845372), (151.211428, -33.845192)]
STATION = [(151.212059, -33.846646), (151.211983, -33.846516), (151.211936, -33.846435), (151.211927, -33.846415), (151.211893, -33.84634),
           (151.211873, -33.846295), (151.211865, -33.846276), (151.211846, -33.846221), (151.211768, -33.846021), (151.211753, -33.84598),
           (151.211746, -33.845961), (151.211728, -33.845914), (151.211715, -33.845877), (151.211688, -33.845806), (151.211655, -33.845715),
           (151.211644, -33.84568), (151.211579, -33.845492), (151.211555, -33.84542), (151.211497, -33.845198), (151.211483, -33.845147),
           (151.211473, -33.845106), (151.211612, -33.84507), (151.211825, -33.845613), (151.212036, -33.846172), (151.212068, -33.846254),
           (151.212122, -33.846393), (151.212207, -33.84661), (151.212059, -33.846646)]
CANOPY = [(151.211983, -33.846157), (151.211888, -33.846184), (151.211868, -33.846138), (151.211772, -33.845884), (151.211683, -33.845652),
          (151.211657, -33.845579), (151.211746, -33.845552), (151.211778, -33.845628), (151.211869, -33.84586), (151.211969, -33.846113),
          (151.211983, -33.846157)]
AWNING = [(151.211753, -33.84598), (151.211713, -33.84599), (151.211689, -33.845925), (151.211728, -33.845914), (151.211746, -33.845961), (151.211753,
          -33.84598)]
STAIRS = [(151.212068, -33.846708), (151.21202, -33.846612), (151.211947, -33.846488)]
PIERS = [(151.212035, -33.846804), (151.211867, -33.846454), (151.211786, -33.846261), (151.211721, -33.8461), (151.211609, -33.845807), (151.211557,
         -33.845658), (151.211521, -33.845552)]
VIADUCT = [(151.212613, -33.846655), (151.212104, -33.846741), (151.212085, -33.846704), (151.212059, -33.846646), (151.212207, -33.84661),
           (151.212122, -33.846393), (151.212068, -33.846254), (151.212036, -33.846172), (151.211825, -33.845613), (151.211909, -33.845592),
           (151.212052, -33.845566), (151.212096, -33.845557), (151.212193, -33.845834), (151.212412, -33.845787), (151.212419, -33.845807),
           (151.212426, -33.845826), (151.212208, -33.845876), (151.2123, -33.846183), (151.212525, -33.846138), (151.21253, -33.846156), (151.212514,
           -33.846158), (151.212537, -33.846266), (151.21259, -33.846525), (151.212613, -33.846655)]
# the vaults under the expressway beside the station, which the map has as buildings (ways 1069460235 and 1069460237)
VAULTS = [[(151.21238, -33.845741), (151.212412, -33.845787), (151.212193, -33.845834), (151.212096, -33.845557), (151.211659, -33.84421),
          (151.211822, -33.844167), (151.211971, -33.844596), (151.212176, -33.845107), (151.21238, -33.845741)], [(151.212426, -33.845826),
          (151.212525, -33.846138), (151.2123, -33.846183), (151.212208, -33.845876), (151.212426, -33.845826)]]
# the two tracks beside and beyond the platform, and the bridge's cycleway south of the ramp (OpenStreetMap)
WEST_TRACK = [(151.212025, -33.846522), (151.211952, -33.846381), (151.211884, -33.846228), (151.211804, -33.846023), (151.21174, -33.845866), (151.211698, -33.845755), (151.211567, -33.845393), (151.21154, -33.845299)]
EAST_TRACK = [(151.212098, -33.8464), (151.212055, -33.846289), (151.212001, -33.846148), (151.211985, -33.846108), (151.211874, -33.845829), (151.21179, -33.845609), (151.211612, -33.845175)]
CYCLEWAY = [(151.212113, -33.846807), (151.212198, -33.846971), (151.212291, -33.847206), (151.212355, -33.847444), (151.212392, -33.847593)]
# the landing: benches, the bubbler, the repair stand, the hoops for parked bicycles, the counter (OpenStreetMap), and the
# piece cut from the bridge's parapet (the design map; its middle and the bearing it lies on)
BENCHES = [(151.211407, -33.845166), (151.211397, -33.845122)]
BUBBLER, REPAIR, HOOPS, COUNTER = (151.211389, -33.845179), (151.211391, -33.845097), (151.211246, -33.845091), (151.211371, -33.84508)
RELIC, RELIC_BEARING = (151.211382, -33.845022), 151.4

TOP, FOOT, FLAT = 43.6, 40.0, 10.0     # the ramp's levels at the bridge and at its foot, and how far it runs level from the bridge
PAVED, EDGE = 1.55, 1.9                # half widths: of the paving (3.1 m between its edges), and out to the balustrades
CUT = (-4.0, 4.7)                      # the parapet's opening, metres along it (northward) from where the way meets the bridge
PARAPET = 1.9                          # the parapet's inner face, from the middle of the bridge's cycleway
LEAN, HOOP, HOOP_H = 0.24, 0.3, 1.4    # the balustrade: how far its top leans out, the hoops' pitch, their height
HULL = [(1.0, -0.2), (0.97, -0.42), (0.36, -1.05), (-0.36, -1.05), (-0.97, -0.42), (-1.0, -0.2)]  # the hull's section: share of EDGE, metres down
STONE = dict(base='#b3a792', warm='#8f6453', cool='#6d7976', green='#999a7c', dark='#44443f', pale='#d6d2c6')   # a shade deeper than the stone: the app's sun lifts them
BRONZE, RAIL, STEEL, CONCRETE, GRANITE = '#4a3c30', '#6d5f50', '#656b6d', '#bfb5a3', '#b3a78f'

# The viaduct from the pylons to the station. With no height of its own for it the bake took the ground, which here is the
# ground model's smoothed viaduct, and added a bridge's 6.5 m: the road sagged to 35 m over Broughton Street and rose to 48 m
# at the station. (metres north of the map's centre, deck level): 53 m at the pylons, the ramp's top, then the viaduct's own
# top in the ground model at the station. North of EASE[0] it gives way, by EASE[1], to what the bake finds.
APPROACH = [(2081.0, 53.0), (2439.4, TOP), (2506.0, 42.2), (2573.0, 41.0), (2640.0, 39.6)]
EASE = (2575.0, 2630.0)
CORRIDOR = (185.0, 365.0)                                         # east of the map's centre, from and to
APPROACH_WAYS = {142518156, 1465246920, 142518149}                # its paths: the cycleway, its last piece, the eastern walkway
HAND_DRAWN = {RAMP_WAY, STAIRS_WAY}                               # drawn here; the bake keeps their heights but lays no deck

local = lambda pts: np.column_stack(fwd(*np.array(pts, 'f8').T))
def level(n): return np.interp(n, *np.array(APPROACH).T)


def ramp_line():
    """The ramp's centreline, its surveyed corners eased."""
    g = LineString(local(RAMP)); s = np.linspace(0, g.length, int(g.length * 2) + 1); p = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
    e = np.exp(-(np.arange(-16, 17) / 4.0) ** 2 / 2); q = np.stack([np.convolve(np.pad(p[:, k], 16, 'edge'), e / e.sum(), 'valid') for k in (0, 1)], 1); w = np.clip(np.minimum(s, g.length - s) / 6, 0, 1)[:, None]
    return LineString(p + (q - p) * w)


LINE = ramp_line()
def ramp_level(p):
    s = shapely.line_locate_point(LINE, shapely.points(np.asarray(p, 'f8')[..., :2])); return np.interp(s, [0, FLAT, LINE.length], [TOP, TOP, FOOT])


def deck_level(way, cl, p, z, zg):
    """Heights for a deck the bake has guessed, or None to leave it: way is its OpenStreetMap id (None for a railway), cl its
    class, p its points, z the guess and zg the ground there."""
    if way == RAMP_WAY: return ramp_level(p)
    if way is not None and cl > 5 and way not in APPROACH_WAYS: return None
    near = (p[:, 0] > CORRIDOR[0]) & (p[:, 0] < CORRIDOR[1]) & (p[:, 1] > APPROACH[0][0]) & (p[:, 1] < EASE[1])
    if not near.any(): return None
    w = np.where(near, np.clip((EASE[1] - p[:, 1]) / (EASE[1] - EASE[0]), 0, 1), 0)
    return z + (np.maximum(level(p[:, 1]), zg + 0.3) - z) * w


# ------------------------------------------------------------------ drawing
def solid(m, v, f):
    """A closed solid, wound so its faces look out."""
    v, f = np.asarray(v, 'f8'), np.asarray(f).reshape(-1, 3); t = v[f] - v.mean(0)
    m.add(v, f if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) >= 0 else f[:, ::-1])


def normals(line):
    """Unit vectors to the left at each point of a line, lengthened at a corner so that offsets stay parallel."""
    d = np.diff(line, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
    k = a + b; k /= np.linalg.norm(k, axis=1)[:, None]; return k / np.maximum((k * b).sum(1), .5)[:, None]


def sweep(m, line, section, z):
    """A convex section carried along a line: section is (metres left of the line, metres above z), one for all its points or
    one for each; z the line's heights."""
    line = np.asarray(line, 'f8'); k = len(line); sec = np.broadcast_to(np.asarray(section, 'f8'), (k, *np.shape(section)[-2:])); h = sec.shape[1]; n = normals(line)
    xy = line[:, None] + n[:, None] * sec[..., :1]; v = np.concatenate([xy, (np.broadcast_to(z, k)[:, None] + sec[..., 1])[..., None]], 2).reshape(-1, 3)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(k - 1), np.arange(h), indexing='ij')); a, b, c, d = i * h + j, i * h + (j + 1) % h, (i + 1) * h + (j + 1) % h, (i + 1) * h + j
    caps = [[0, q + 1, q] for q in range(1, h - 1)] + [[(k - 1) * h, (k - 1) * h + q, (k - 1) * h + q + 1] for q in range(1, h - 1)]
    solid(m, v, np.concatenate([np.column_stack([a, b, c]), np.column_stack([a, c, d]), caps]))


def bar(a, b, c, d): return [(a, c), (b, c), (b, d), (a, d)]      # a section from a to b across and c to d up
def column(m, x, y, r, z0, z1, n=20, flute=0.0, spread=1.0):
    t = np.arange(n) * 2 * np.pi / n; q = r * (1 - flute * (np.arange(n) % 2)); c, s = np.cos(t), np.sin(t)
    v = np.vstack([np.column_stack([x + q * c, y + q * s, np.full(n, z0)]), np.column_stack([x + spread * q * c, y + spread * q * s, np.full(n, z1)]), [[x, y, z0], [x, y, z1]]])
    a = np.arange(n); j = (a + 1) % n; solid(m, v, np.concatenate([np.column_stack([a, j, n + j]), np.column_stack([a, n + j, n + a]), np.column_stack([np.full(n, 2 * n), j, a]), np.column_stack([np.full(n, 2 * n + 1), n + a, n + j])]))
def block(m, x, y, bearing, along, across, z0, z1):
    t = math.radians(bearing); d = np.array([math.sin(t), math.cos(t)]) * along / 2; sweep(m, [np.array([x, y]) - d, np.array([x, y]) + d], bar(-across / 2, across / 2, 0, z1 - z0), z0)
def flat(m, poly, z):
    """A polygon laid at heights z(points), facing up."""
    import mapbox_earcut as earcut
    for g in shapely.get_parts(poly):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        rings = [shapely.get_coordinates(r)[:-1] for r in [g.exterior, *g.interiors]]; v = np.concatenate(rings); t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3)
        if not len(t): continue
        e = v[t]; cr = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])
        m.add(np.column_stack([v, z(v)]), np.where((cr < 0)[:, None], t[:, ::-1], t))
def dense(line, step):
    g = LineString(line); return shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(0, g.length, max(2, int(round(g.length / step)) + 1))))
def curve(pts, step=0.4):
    """A smooth line through points (Catmull-Rom)."""
    p = np.asarray(pts, 'f8'); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, 9)[:-1, None]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return dense(np.vstack([*out, p[-2:-1]]), step)


# ------------------------------------------------------------------ the ramp
# At the bridge the ramp opens out to the parapet's cut: its frame there is (a, b), a metres north along the bridge from where
# the way meets it and b metres out from the middle of the cycleway.
_c = local(CYCLEWAY); _n = (_c[0] - _c[1]) / np.linalg.norm(_c[0] - _c[1]); _w = np.array([-_n[1], _n[0]])
def at_bridge(a, b): return _c[0] + _n * a + _w * b


def edges():
    """The deck's two edges from the bridge to the foot: the outer (west) one, and the one beside the viaduct."""
    s = np.arange(16, LINE.length, 1.0); s = np.append(s, LINE.length); p = shapely.get_coordinates(shapely.line_interpolate_point(LINE, s)); n = normals(p)
    # going north the west side is on the left
    west = np.vstack([curve([at_bridge(*q) for q in ((CUT[0], PARAPET), (-3.0, 3.0), (-2.7, 4.6), (-2.6, 6.3), (-1.3, 7.95), (.7, 8.95), (4.2, 9.0))] + [p[0] + n[0] * EDGE])[:-1], p + n * EDGE])
    east = np.vstack([curve([at_bridge(*q) for q in ((CUT[1], PARAPET), (5.7, 3.0), (9.1, 4.1))] + [p[0] - n[0] * EDGE])[:-1], p - n * EDGE])
    return west, east


def paving(P, deck):
    """The deck's stone: eyes along its middle, and round them the two eels, crossing between every eye and the next. All in
    one plane, cut out of each other: the map's heights are kept to a sixteenth of a metre, too coarse for one laid on another."""
    pitch, s0, s1 = 1.95, 14.5, LINE.length - 7; k = int((s1 - s0) / pitch); s1 = s0 + k * pitch
    inner = lambda q: q.intersection(rect(s0 - 9, -PAVED, LINE.length, PAVED)); s = np.linspace(s0, s1, 8 * k + 1)
    def eel(side, head, tail):
        """One eel: beside every eye on alternate sides, then on past the last ones, by its (metres along, across, half width)."""
        w = side * 1.2 * np.cos(np.pi * (s - s0) / pitch); h = np.full(len(s), .27); q = np.vstack([np.array(head), np.column_stack([s, w, h]), np.array(tail)])
        q = np.column_stack([np.interp(np.linspace(0, len(q) - 1, 3 * len(q)), np.arange(len(q)), q[:, j]) for j in range(3)]); n = normals(q[:, :2])
        return inner(Polygon(np.vstack([q[:, :2] + n * q[:, 2:], (q[:, :2] - n * q[:, 2:])[::-1]])).buffer(0))
    d, u = s0, s1; e = 1 if k % 2 == 0 else -1     # which side each eel is on at the last eye
    # the grey one's head lies at the top of the ramp, with an eye of its own; the brown one's tail curls away beside it
    cool = eel(1, [(d - 7.2, -.35, .02), (d - 7.0, -.38, .26), (d - 6.4, -.42, .42), (d - 5.6, -.4, .42), (d - 4.6, -.25, .33), (d - 3.4, .1, .29), (d - 2.2, .55, .27), (d - 1, 1.0, .27)], [(u + 1, e * .8, .24), (u + 2.4, 0, .17), (u + 4, -e * .5, .05)])
    warm = eel(-1, [(d - 4.6, .95, .03), (d - 4.0, .8, .12), (d - 3.2, .5, .17), (d - 2.4, .1, .2), (d - 1.2, -.75, .26)], [(u + 1, -e * .8, .24), (u + 1.9, -e * .2, .3), (u + 2.7, e * .2, .3), (u + 3.4, e * .4, .04)])
    at = s0 + pitch * np.arange(k + 1); eye = lambda a, b: shapely.union_all([ellipse(q, 0, a, b, 16) for q in at])
    rings = [eye(.88, .92), eye(.66, .72), eye(.42, .47), eye(.18, .21)]; cool = cool.difference(rings[1]); warm = warm.difference(rings[1]).difference(cool); spot = ellipse(d - 6.3, -.42, .2, .1, 10)
    layers = [('warm', warm.union(spot)), ('cool', cool.difference(spot)), ('green', rings[0].difference(rings[1]).difference(cool).difference(warm)), ('dark', rings[1].difference(rings[2])), ('pale', rings[2].difference(rings[3])), ('dark', rings[3])]
    line = shapely.get_coordinates(LINE); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; nl = normals(line)
    def lay(q): return np.column_stack([np.interp(q[:, 0], sl, line[:, k]) + np.interp(q[:, 0], sl, nl[:, k]) * q[:, 1] for k in (0, 1)])
    z = lambda v: ramp_level(v) + .0625; cells = [rect(a, -PAVED, a + 2, PAVED) for a in np.arange(16, LINE.length, 2.0)]; cells[-1] = rect(cells[-1].bounds[0], -PAVED, LINE.length, PAVED)
    rest = shapely.union_all([g for _, g in layers]); fan = deck.difference(shapely.transform(rect(16, -4, LINE.length, 4).segmentize(1.0), lay))
    for name, g in layers + [('base', rect(16, -PAVED, LINE.length, PAVED).difference(rest))]:
        for q in shapely.intersection(g, cells): flat(P(STONE[name]), shapely.transform(shapely.segmentize(q, 1.0), lay), z)
    before = shapely.transform(shapely.segmentize(rect(s0 - 9, -PAVED, 16, PAVED), 1.0), lay)
    for name, g in layers: flat(P(STONE[name]), shapely.transform(g.intersection(rect(s0 - 9, -PAVED, 16, PAVED)), lay).buffer(0), z)
    flat(P(STONE['base']), fan.difference(shapely.transform(rest.intersection(rect(s0 - 9, -PAVED, 16, PAVED)), lay).buffer(0)), z)
    for q in lay(np.column_stack([np.arange(3, LINE.length - 1, .85), np.zeros(len(np.arange(3, LINE.length - 1, .85)))])):   # steel studs down the middle, which glint and read as lights
        flat(P('#dcd9d0', LIT), rect(q[0] - .06, q[1] - .06, q[0] + .06, q[1] + .06), lambda v: ramp_level(v) + .125)


def balustrade(P, line, out):
    """The bronze side of the ramp along one edge: out is +1 where outside is on the line's left."""
    bronze, line = P(BRONZE, DARK), dense(line, .5); z = ramp_level(line)
    sweep(bronze, line, [(out * o, h) for o, h in ((-.35, .05), (.02, .05), (.05, .2), (.1, .2), (.1, -.25), (-.35, -.1))], z)     # the apron, turned up into the hoops
    sweep(P(RAIL, DARK), line, bar(-out * .24, -out * .33, 1.02, 1.1), z)                                                         # the handrail
    sweep(P('#d8b47a', LIT), line, bar(-out * .26, -out * .31, .995, 1.02), z)                                                    # and the light under it
    g = LineString(line); s = np.arange(HOOP / 2, g.length, HOOP); mid, a, b = (shapely.get_coordinates(shapely.line_interpolate_point(g, s + d)) for d in (0, -.04, .04))
    d = b - a; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.column_stack([-d[:, 1], d[:, 0]]) * out; zs = ramp_level(mid)
    def at(u, h): return np.column_stack([mid + d * u + o * (.06 + (LEAN - .06) * h / HOOP_H), zs + h])
    legs = HOOP / 4; arch = [(legs * math.cos(t), HOOP_H - .1 + .1 * math.sin(t)) for t in np.linspace(0, math.pi, 4)]; path = [(legs, .1), *arch, (-legs, .1)]; w = .032; ch = HOOP_H - .1
    ring = lambda e: [(u + (e if u > 0 else -e), h + (e if h > ch else 0)) for u, h in path]
    V = np.stack([at(*q) for q in ring(w) + ring(-w)], 1); k = len(path); f = np.array([[i, i + 1, k + i + 1, i, k + i + 1, k + i] for i in range(k - 1)]).reshape(-1, 3)
    if out > 0: f = f[:, ::-1]
    bronze.add(V.reshape(-1, 3), (f[None] + np.arange(len(V))[:, None, None] * 2 * k).reshape(-1, 3))
    j = np.arange(3, len(mid), 6); t = d[j] * .05; q = lambda off, h, e: np.column_stack([mid[j] + o[j] * off + e * t, zs[j] + h])   # the raking posts that hold the handrail
    V = np.stack([q(-.02, .1, -1), q(-.02, .1, 1), q(-.26, 1.03, 1), q(-.26, 1.03, -1), q(.1, .6, 0)], 1); f = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 2], [4, 0, 3], [4, 3, 2], [1, 0, 4]])
    if out < 0: f = f[:, ::-1]
    P(BRONZE, DARK).add(V.reshape(-1, 3), (f[None] + np.arange(len(V))[:, None, None] * 5).reshape(-1, 3))


def ramp():
    P = Paint(); west, east = edges(); deck = Polygon(np.vstack([west, east[::-1]])).buffer(0)
    line = shapely.get_coordinates(LINE); s = np.arange(16, LINE.length, 2.0); s = np.append(s, LINE.length); p = shapely.get_coordinates(shapely.line_interpolate_point(LINE, s)); z = ramp_level(p)
    # the hull, shallower where it nears the ground at the foot, and under the flat head a thinner one to the parapet
    deep = np.interp(LINE.length - s, [0, 30], [.35, 1.0]); sweep(P(STEEL), p, [[(x * EDGE, h * f) for x, h in HULL] for f in deep], z)
    fan = deck.difference(LINE.buffer(3).intersection(substring(LINE, 16, LINE.length).buffer(3, cap_style='flat'))); fan = max(shapely.get_parts(fan), key=lambda g: g.area)
    ring = shapely.get_coordinates(fan.simplify(.05).exterior)[:-1]; m = P(STEEL); lower = shapely.get_coordinates(shapely.affinity.scale(fan.simplify(.05), .8, .8).exterior)[:-1]
    k = len(ring); hi, mi, lo = (np.column_stack([q, np.full(k, TOP + h)]) for q, h in ((ring, -.1), (ring, -.42), (lower, -.95))); m.loft(lo, mi); m.loft(mi, hi); m.face(lower, lambda i: lo[i]); m.face(ring, lambda i: hi[i])
    slab = deck.segmentize(3); flat(P(STONE['base']), slab, lambda v: ramp_level(v) - .02)             # one plate under the stone, which the far view keeps
    # the paving stops at the bronze aprons but runs out to the bridge and the foot
    ends = [at_bridge(CUT[0] + .35, PARAPET + 1), at_bridge(CUT[0] + .35, PARAPET), at_bridge(CUT[1] - .35, PARAPET), at_bridge(CUT[1] - .35, PARAPET + 1)]
    paving(P, deck.buffer(-(EDGE - PAVED)).union(Polygon(ends).intersection(deck)))
    balustrade(P, west, 1); balustrade(P, east, -1)
    for x, y in local(PIERS): column(P(CONCRETE), x, y, .5, 28.0, float(ramp_level(np.array([[x, y]]))[0]) - .9, 24, .1, 1.12)
    # the landing
    g0 = FOOT - .3; seat = P('#9b7a55')
    for x, y in local(BENCHES): block(seat, x, y, 168, 2.4, .55, g0 + .62, g0 + .8); block(P(GRANITE), x, y, 168, 2.0, .4, g0 - 1, g0 + .62)
    (x, y), = local([RELIC]); block(P(CONCRETE), x, y, RELIC_BEARING, 8.7, .45, g0 - 2, g0 + 1.25); block(P(CONCRETE), x, y, RELIC_BEARING, 8.8, .65, g0 + 1.25, g0 + 1.45)
    for q, h, c in ((BUBBLER, 1.0, '#8d9394'), (REPAIR, 1.5, '#2f6b8f'), (COUNTER, 2.3, '#33383b')): (x, y), = local([q]); block(P(c), x, y, 60, .4, .25, g0 - 1, g0 + h)
    (x, y), = local([HOOPS])
    for i in range(3): block(P('#8d9394'), x, y + 1.1 * (i - 1), 90, .9, .07, g0 - 1, g0 + .8)
    return P.models('Patyegarang Cycleway', 'Bridge')


# ------------------------------------------------------------------ what it stands against
def viaduct():
    """The viaduct's west face, from the station past the stairs and the parapet's cut to where the deck carries on alone;
    the station's top, platform and canopy; and the stairs."""
    P = Paint(); stone = P(CONCRETE); st = Polygon(local(STATION)); top = lambda v: level(v[:, 1]) - .5
    for g in (st, *(Polygon(local(q)) for q in (VIADUCT, *VAULTS))):                                   # the station's part, and the motorway's beside it
        ring = dense(shapely.get_coordinates(shapely.geometry.polygon.orient(g).exterior), 4)[:-1]
        stone.loft(np.column_stack([ring, np.full(len(ring), 24.)]), np.column_stack([ring, top(ring)])); flat(P('#8f887b'), Polygon(ring), top)
    face = local(STATION[20::-1])                                                                       # the station's side to the park, north to south
    cyc = dense(local(CYCLEWAY), 2); side = lambda q, off: q - normals(q) * off                          # southward along the bridge, west is on the right
    south = side(cyc, PARAPET); south = south[south[:, 1] < at_bridge(CUT[0], PARAPET)[1]]; stub = np.array([at_bridge(11.2, PARAPET), at_bridge(CUT[1], PARAPET)]); cut = np.array([at_bridge(CUT[1], PARAPET), at_bridge(CUT[0], PARAPET)])
    behind = local([(151.212103, -33.846741), (151.212059, -33.846646)])                                # the wall between the stairs and the tracks
    for line, rail in ((face, 1), (stub, 1), (behind, 1), (cut, 0), (np.vstack([cut[1:], south]), 1)):
        q = dense(line, 3); z = level(q[:, 1]); sweep(stone, q, [[(0, 24 - h), (.45, 24 - h), (.45, -.3), (0, -.3)] for h in z], z)
        sweep(P(GRANITE), q, bar(-.35, .1, -1.0, -.55), z); sweep(P(GRANITE), q, bar(-.2, .1, -1.25, -1.0), z)      # the cornice, its two steps
        if rail: sweep(stone, q, bar(0, .35, -.3, 1.0), z); sweep(P(GRANITE), q, bar(-.08, .43, 1.0, 1.15), z)
    # the bridge's deck under and beside the cycleway: out to the ramp and the first step, and across to the tracks
    q = np.vstack([[at_bridge(11.4, 0)], cyc]); z = level(q[:, 1]); sweep(P('#9a948a'), q, bar(-2.9, PARAPET + .05, -.5, -.14), z)
    # Burton Street's arch through the viaduct, and the station's door
    g = LineString(face); s = g.project(shapely.points(local([(151.211893, -33.84634)])[0])); arch = [(6.2 * math.cos(t), 36.0 + 4.4 * math.sin(t)) for t in np.linspace(0, math.pi, 17)]
    def on_face(s0, pts, m, off):
        a, b = (np.array(g.interpolate(s0 + d).coords[0]) for d in (-6, 6)); d = (b - a) / np.linalg.norm(b - a); o = np.array([d[1], -d[0]]) * 1.0; c = (a + b) / 2
        m.face(pts, lambda i: np.array([*(c + d * pts[i][0] + o * off), pts[i][1]]))
    on_face(s, [(6.8, 28), *[(1.1 * u, 36 + (h - 36) * 1.1) for u, h in arch], (-6.8, 28)], P(GRANITE), .2); on_face(s, [(6.2, 28), *arch, (-6.2, 28)], P('#2b2a28', DARK), .27)
    aw = Polygon(local(AWNING)); c = np.array(aw.centroid.coords[0]); on_face(g.project(shapely.points(c)), [(-3.2, 28), (3.2, 28), (3.2, 40.0), (-3.2, 40.0)], P('#3a3f40', DARK), .2)
    r = shapely.get_coordinates(shapely.geometry.polygon.orient(aw).exterior)[:-1]; m = P('#46605f'); lo, hi = (np.column_stack([r, np.full(len(r), h)]) for h in (40.0, 40.7)); m.loft(lo, hi); m.cap(hi); m.face(r[::-1], lambda i: lo[::-1][i])
    # the island platform between the tracks, and its canopy
    a, b = LineString(local(WEST_TRACK)), LineString(local(EAST_TRACK)); wt, et = (dense(q, 4) for q in (a.coords, b.coords))
    pf = Polygon(np.vstack([wt - normals(wt) * 1.6, (et + normals(et) * 1.6)[::-1]])).buffer(0); pf = max(shapely.get_parts(pf), key=lambda q: q.area)
    r = shapely.get_coordinates(shapely.geometry.polygon.orient(pf).exterior)[:-1]; m = P('#7f7b73'); up = np.column_stack([r, level(r[:, 1]) + 1.0]); m.loft(up - [0, 0, 1.6], up); flat(m, Polygon(r), lambda v: level(v[:, 1]) + 1.0)
    r = dense(shapely.get_coordinates(shapely.geometry.polygon.orient(Polygon(local(CANOPY))).exterior), 5)[:-1]; m = P('#c4c8c7'); up = np.column_stack([r, level(r[:, 1]) + 4.9]); m.loft(up - [0, 0, .4], up); flat(m, Polygon(r), lambda v: level(v[:, 1]) + 4.9)
    m.face(r[::-1], lambda i: (up - [0, 0, .4])[::-1][i])
    ax = shapely.get_coordinates(shapely.minimum_rotated_rectangle(Polygon(r)).exterior)[:4]; e = sorted(((ax[i] + ax[(i + 1) % 4]) / 2 for i in range(4)), key=lambda q: q[1]); mid = dense([e[0], e[-1]], 8)
    for x, y in mid[1:-1]: block(P('#4c5557'), x, y, 0, .3, .3, float(level(y)), float(level(y)) + 4.6)
    # the 55 steps: here 28, for the ground they come down to is drawn high
    s = local(STAIRS); s[0] -= (s[1] - s[0]) * .04; z0, z1 = float(level(s[0, 1])), 38.0; tread = LineString(s); n = 28; q = shapely.get_coordinates(shapely.line_interpolate_point(tread, np.linspace(0, tread.length, n + 1)))
    rise = float(snap((z0 - z1) / n)); legs = np.linalg.norm(np.diff(s, axis=0), axis=1); high = round(n * legs[0] / legs.sum()); head, top = s[0], z0 - rise
    for a, b, k in ((s[1], s[0], high), (s[2], s[1], n - high)):          # down from the bridge, a flight for each straight length, the lower one starting where the upper one ends
        e = (b - a) / np.linalg.norm(b - a); left = np.array([-e[1], e[0]]); step, _ = flight(P('#b7afa0'), head - left * 1.15, left * 2.3, (b - a) / k, 34, top, rise, k, landing=1); head = head - step * k; top -= rise * k
    sweep(stone, q, [[(-1.5, 32 - h), (-1.15, 32 - h), (-1.15, 1.0), (-1.5, 1.0)] for h in np.linspace(z0, z1, n + 1)], np.linspace(z0, z1, n + 1))
    return P.models('Milsons Point station viaduct', 'Bridge')


def cycle_ramp(): return ramp() + viaduct()
