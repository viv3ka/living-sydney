"""Federation Wharf and the Princes Walk Vaults, Melbourne: the two levels of the Yarra's north bank between Princes Bridge and
Birrarung Marr, hand-built as painted pieces (cities/painted.py) in Federation Square's frame.

Princes Walk runs along the top, falling from 10 m by the bridge to 5 m. Its south side is a bluestone retaining wall of 1889-90 (A. W.
McKenzie, for the City of Melbourne) with brick vaults behind round arches, three to a bay between ten granite-capped piers, its parapet
stepping down at each. The arches open on a terrace at 4 to 3 m, from which decks, steps and planted banks go down to a quay a metre
above the river. The vaults were made over as bars and offices by Six Degrees Architects (2003-07), who added the glass lift.

The bake's ground is one surface with nodes 31 m apart, so it cannot hold two levels: `cut` takes the lower one out of it, and all of it is
drawn here. Princes Walk and the garden behind are a thin floor laid on the survey over ground kept just below.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), good to 25 cm: every level; where the piers stand (15.6 m apart, by the crest of the
    wall) and the steps in the parapet; the heights of the lift and the shades. Princes Walk's level is read by tools/dev/square_levels.py.
  Vicmap aerial imagery (State of Victoria): the shades, the service bars' roofs, the steps, lawn and garden beds.
  OpenStreetMap (ODbL): the quay's edges, the lift, the paths and their stairs, the river's edge, and the oval building in the garden.
  City of Melbourne, census of cafés and restaurants with seating, 2025 (CC BY 4.0): the two bars, and how many seats each has outside.
  Photographs by Paul Allister on the architects' page: the arches' shape and size, stone, piers and lamps, decks and the lift. Looked at,
    not copied.
Estimates: which arches are doors or windows; that the last arch is the first of its bay (the vaults are numbered to 19); the furniture; and the
oval building, which was mapped in 2026 but is in neither the survey nor the aerial: its height and look are not known, so it is kept low and plain.
"""
import functools, math
import numpy as np
import shapely
from shapely import contains_xy, transform, union_all
from shapely.geometry import Polygon, Point, LineString, box as rect
import cities.melbourne_federation_square as S
from cities.painted import Paint, LIT, DARK, GLASS
from cities.classical import Frame, gon

# The wall's own axes: t metres along it to the east-south-east, d out from it toward the river. (b, a) are the square's.
O = np.array([-92.4, -65.5]); U = np.array([136.8, -41.6]); U = U / np.hypot(*U); N = np.array([U[1], -U[0]])
FACE = 1.1                                                     # d of the arches' face
RIVER = [(-145.8, -65.1), (-142.1, -66.3), (-114.2, -73.4), (-105.5, -77.7), (-95.9, -82.6), (-79.4, -87.8), (-49.6, -97.2), (-18.9, -107.0), (12.2, -117.2), (42.2, -127.7), (54.9, -131.9), (66.7, -132.1), (84, -138.3)]   # the river's edge, (b, a)
END = 143.0                                                    # where the wall runs out into the bank, t
PIERS = [1.9 + 15.6 * i for i in range(-1, 9)]                 # ten of them, t
TOPS = [11.0, 10.65, 10.1, 9.45, 8.75, 8.05, 7.4, 6.85, 6.35, 5.8]   # the parapet's top in the bay east of each pier
ARCHES = [PIERS[1 + i // 3] + 3.2 + 4.6 * (i % 3) for i in range(19)]
# The terrace: (t from, t to, d where its top ends, d where the quay begins, what the drop is), and its level at the joints
ZONES = [(-24.6, 2.5, 10.6, 10.6, 'deck'), (2.5, 14.3, 7.2, 12.6, 'steps'), (14.3, 26.5, 12.2, 12.2, 'deck'), (26.5, 34.5, 11.6, 11.6, 'deck'), (34.5, 45, 9.6, 13.2, 'bed'),
         (45, 65.5, 9.2, 13.2, 'lawn'), (65.5, 68.3, 7.3, 11.4, 'steps'), (68.3, 93.5, 11.6, 11.6, 'deck'), (93.5, 105, 8.0, 13.4, 'bed'), (105, END, 8.0, 13.4, 'bed'), (END, 158, 8.0, 13.4, 'bed')]
LEVEL_T, LEVEL_Z = (-24.6, 2.5, 14.3, 26.5, 34.5, 45, 65.5, 68.3, 93.5, 105, END, 158), (4.1, 4.1, 3.7, 3.55, 3.5, 3.25, 3.1, 3.05, 2.8, 2.72, 2.95, 3.0)
QUAY = 1.05
STAIR = (-8.1, 1.3, .35, 2.6, 10.0, 4.1)                       # down the wall by the lift: t, d, levels
LANE = (105.0, 4.0, 1.45)                                      # from here on the lane under the wall climbs, this wide, by so much, to meet Princes Walk
OVAL = [(-17.6, -66.7), (-22.7, -65.6), (-25.6, -66.0), (-27.2, -68.1), (-27.1, -70.3), (-24.4, -72.6), (-22.0, -74.2), (-18.8, -75.5), (-17.0, -75.9), (-12.9, -76.2), (-9.9, -75.5), (-8.5, -73.7), (-9.1, -71.0), (-12.8, -68.5)]


def ba(t, d): t, d = np.broadcast_arrays(np.asarray(t, 'f8'), np.asarray(d, 'f8')); return O + t[..., None] * U + d[..., None] * N
def td(b, a): b, a = np.asarray(b, 'f8') - O[0], np.asarray(a, 'f8') - O[1]; return b * U[0] + a * U[1], b * N[0] + a * N[1]
def plan(ring): return Polygon(ba(*np.array(ring, 'f8').T))      # a ring of (t, d) as a polygon in (b, a)
def strip(t0, t1, d0, d1): return plan([(t0, d0), (t1, d0), (t1, d1), (t0, d1)])


@functools.lru_cache(None)
def lower():
    """The wharf in plan, from the wall to the river."""
    e = plan([(-40, 1.95), (-8.6, 1.95), (-8.6, .35), (END, .35), (END, 8.0), (150, 8.0), (180, 19.5), (180, 60), (-40, 60)]); r = Polygon(RIVER + [(84, 40), (-145.8, 40)])
    bridge = Polygon([(-145.8, -70), (-145.8, -62.9), (-115.2, -71.0), (-115.1, -80)]).difference(strip(-40, 0, -9, ZONES[0][2]))      # the quay goes on under Princes Bridge
    return union_all([e.intersection(rect(-115.2, -150, 90, 0)), bridge]).intersection(r).buffer(0)


@functools.lru_cache(None)
def upper():
    """Princes Walk and the garden behind it, up to the square's deck."""
    q = Polygon([(-140, -40), *ba([-45, -8.6], 1.9), *ba([-8.6, END], .4), (49.4, -98), (49.4, -52), (30, -45), (-105, -30)]).intersection(rect(-115.2, -140, 60, 0))
    return q.difference(union_all([lower().buffer(.02), Polygon(S.DECK)] + [rect(b0, a0, b1, a1) for b0, b1, a0, a1 in S.STAIRS] + [LineString(r[:2]).buffer(r[2] / 2, cap_style='flat') for r in S.RAMPS])).buffer(-.05).buffer(.05, join_style='mitre')


def terrace(t): return np.interp(t, LEVEL_T, LEVEL_Z)


def low(t, d):
    """The wharf's level: the terrace, what drops from it, the quay, the lane that climbs, and the stair by the lift."""
    t, d = np.broadcast_arrays(np.asarray(t, 'f8'), np.asarray(d, 'f8')); z = np.full(t.shape, QUAY); T = terrace(t)
    for t0, t1, d0, d1, _ in ZONES: z = np.where((t >= t0) & (t < t1) & (d < max(d1, d0 + 1e-6)), QUAY + (T - QUAY) * np.clip((d1 - d) / max(d1 - d0, 1e-6), 0, 1), z)
    t0, w, up = LANE; rise = up * np.clip((t - t0) / (END - t0), 0, 1); z = np.where((t > t0) & (t <= END) & (d < ZONES[-1][2]), T + rise * np.clip((ZONES[-1][2] - d) / (ZONES[-1][2] - w), 0, 1), z)
    t0, t1, d0, d1, hi, lo = STAIR; return np.where((t > t0 - .8) & (t < t1) & (d > d0 - .1) & (d < d1), hi + (lo - hi) * np.clip((t - t0) / (t1 - t0), 0, 1), z)


def floor(x, n):
    """The level people stand on, m AHD, at both levels."""
    b, a = S._plane(x, n); return np.where(contains_xy(lower().buffer(.06), b, a) & ~contains_xy(upper(), b, a), low(*td(b, a)), S._read(S._floors()['bank'], b, a))


def under(x, n):
    """Where the bake's ground is kept: close under Princes Walk. Its nodes on the wharf stay as they are, since `cut` takes the ground out there."""
    b, a = S._plane(x, n); return np.where(contains_xy(upper(), b, a), S._read(S._floors()['bank'], b, a) - .5, -99.)


def _at(): F = Frame(S.LON, S.LAT, S.AXIS); return lambda c: F.O[:2] + F.B[:2] * c[:, :1] + F.A[:2] * c[:, 1:]
def raised(): return [(transform(union_all([lower().buffer(.05), upper().buffer(.05)]), _at()), under, floor)]          # the city's RAISED, and its CUT
def cut(): return [transform(lower().union(LineString(RIVER).buffer(.5, cap_style='flat')), _at())]   # past the river's edge: a hair of land left there would get a sea wall


# The two service bars' footprints and the parasols' poles, which tables keep off, as (t, d, half, half)
def kept(): return [(*map(float, td(b, a)), x, y) for b, a, x, y in ((-62.9, -81.6, 1.9, 1.5), (-24.4, -90.3, 1.9, 1.9), (-10.8, -94.5, 3.7, 2.2), (-2.6, -98.4, 1.1, 2.2), (-18.5, -93.8, 4.2, .6))] + [(t, 5.2, .1, .1) for t in (33.5, 40, 47)]
# The bars, with their seats outside by the council's 2025 census: Riverland in vaults 1-13, Pilgrim in 15-19, taking them to be numbered from the
# bridge; and the floor each has, as (t from, t to, d from, d to)
BARS = [('Riverland Bar', 285, [(3.4, 13.6, 3.7, 6.4), (15.4, 25.6, 3.7, 11.2), (27.5, 33.6, 3.7, 10.7), (35.6, 65.0, 3.7, 8.5)]), ('Pilgrim Bar', 130, [(69.4, 92.6, 3.6, 10.8), (94.2, 104.6, 3.6, 7.2)])]
SIX = 6                                                        # seats at a table
@functools.lru_cache(1)
def tables():
    """The bars' tables with a bench each side, as (t, d): as many as seat the census's number, in loose rows where the photographs show them;
    not each one's place."""
    rng, out = np.random.default_rng(4), []
    for _, seats_, floors in BARS:
        c = [(t, d) for t0, t1, d0, d1 in floors for t in np.linspace(t0 + .9, t1 - .9, int((t1 - t0 - 1.8) / 2.25) + 1) for d in np.linspace(d0, d1 - .9, int((d1 - .9 - d0) / 2.1) + 1)]
        c = [(t + rng.uniform(-.12, .12), d + rng.uniform(-.1, .1)) for t, d in c]
        c = [(t, d) for t, d in c if all(abs(t - x) > hw + 1.0 or abs(d - y) > hd + .95 for x, y, hw, hd in kept())]
        n = math.ceil(seats_ / SIX); assert len(c) >= n, (len(c), n); out += [c[k] for k in sorted(rng.permutation(len(c))[:n])]
    return out
def seats():
    """The city's SEATS here: people sit at the tables above, which are the bars' own."""
    p = _at()(np.array([ba(t, d) for t, d in tables()])); q = _at()(np.array([ba(t + 1, d) for t, d in tables()])); u = q - p
    return [(*map(float, c), float(low(t, d)), round(math.degrees(math.atan2(*e))) % 360, 'bar') for c, e, (t, d) in zip(p, u, tables())]


def federation_wharf():
    F = Frame(S.LON, S.LAT, S.AXIS); W = F.wall(*O, math.degrees(math.atan2(N[0], N[1]))); p, g = Paint(), Paint()
    stone, stone2, granite, joint, steel, coping, iron = p('#2b2e31'), p('#383b3e'), p('#6f6d67'), p('#1b1d1f'), p('#3f444a'), p('#595850'), p('#15171a')
    timber, timber2, white, teal, green, dark, frame = p('#5e3d22'), p('#3a2c22'), p('#b9bbb8'), p('#4f8583'), p('#27503f'), p('#1d1f23'), p('#22262a')
    glow, pane, lamp = p('#4a2a18', GLASS), p('#1b2328', GLASS), p('#ffdf9e', LIT)
    def solid(m, poly, z0, top):
        """A closed solid on a plan in (b, a), from z0 to the surface top(b, a)."""
        from cities.melbourne_com import prism
        for q in shapely.get_parts(poly):
            if q.geom_type != 'Polygon' or q.area < .05: continue
            v, f = prism(q, 0., 1., True); _, at, to = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True); v = v[at]; f = to.reshape(-1)[f]
            z = np.where(v[:, 2] > .5, top(v[:, 0], v[:, 1]) if callable(top) else top, z0(v[:, 0], v[:, 1]) if callable(z0) else z0); m.add(F.O + F.B * v[:, :1] + F.A * v[:, 1:2] + np.array([0, 0, 1.]) * z[:, None], f)
    def grid(m, poly, s, z0, top):
        """The same cut into squares, so the top follows a curved floor; each has its own sides, a hair inside its neighbours'."""
        x0, y0, x1, y1 = poly.bounds
        for i in range(math.floor(x0 / s), math.ceil(x1 / s)):
            for j in range(math.floor(y0 / s), math.ceil(y1 / s)): solid(m, poly.intersection(rect(i * s, j * s, (i + 1) * s, (j + 1) * s)), z0, top)
    beam = lambda m, t0, t1, d0, d1, z0, z1: W.box(m, t0, t1, z0, z1, d0, d1)

    # ---------------------------------------------------------------- Princes Walk and the garden: asphalt, gravel, lawn and planting
    bank = lambda b, a: S._read(S._floors()['bank'], b, a); shelf = lambda b, a: bank(b, a) - 2.2; up = upper()
    lawn = Polygon([(36.5, -52), (47, -52), (45.3, -63.1), (41, -71), (40.6, -88.5), (20, -81.3), (22.5, -89.2), (10.9, -85.5), (8, -76), (13.9, -64), (34.8, -70.2)]); beds = Polygon([(-46.5, -50), (-46.5, -56), (-40.2, -65), (-28, -64), (-10, -67), (8, -76), (13.9, -64), (13.5, -45)])
    sand = Polygon([(-40.2, -65), (-28, -64), (-10, -67), (8, -76), (6, -80.5), (-8, -79.5), (-26.5, -74.8), (-40.2, -70.7)])
    parts, rest = [], up
    for c, q in (('#4d5a2c', lawn), ('#3f4527', beds), ('#8c7a5c', sand)): q = q.intersection(rest); rest = rest.difference(q); parts.append((c, q))
    for c, q in [*parts, ('#5d5e5c', rest)]: grid(g(c), q, 6., shelf, bank)
    line = strip(-6, 128, -4.75, -4.6).intersection(up); grid(g('#a9a9a4'), line, 6., lambda b, a: bank(b, a) - .1, lambda b, a: bank(b, a) + .02)

    # ---------------------------------------------------------------- the wall: ashlar, arches in threes, piers with lamps, a parapet that steps
    P0 = PIERS[0]; ends = PIERS[1:] + [END]
    def arch(u, z0, crown, r, n=14):
        """A round arch's outline down to z0, which may be above its springing."""
        q = Polygon([(u - r, -5), (u + r, -5)] + [(u + r * math.cos(k), crown - r + r * math.sin(k)) for k in np.linspace(0, math.pi, n)]); return q.intersection(rect(u - r - 1, z0, u + r + 1, crown + 1))
    for i, (t0, t1, top) in enumerate(zip(PIERS, ends, TOPS)):
        if i == 0: continue                                   # west of the first pier here the stair and the abutment stand in for it
        mid = lambda t: float(low(t, 2.4)); foot = min(mid(t0 + 1), mid(t1 - 1)) - .4; crown = top - 2.85; mine = [u for u in ARCHES if t0 < u < t1]; r = 1.65
        holes = union_all([arch(u, mid(u) - .4, crown, r) for u in mine]); face = rect(t0, foot, t1, top - 1.7)
        W.relief(stone, face.difference(holes) if mine else face, FACE, .1)
        for z in np.arange(math.ceil(foot / .42) * .42, top - 2.0, .42):                                                                     # courses
            for q in shapely.get_parts(LineString([(t0 + 1, z), (t1 - 1, z)]).difference(union_all([h.buffer(.6) for h in shapely.get_parts(holes)]) if mine else Point(0, -99))):
                a0, a1 = q.bounds[0], q.bounds[2]
                if a1 - a0 > .1: beam(joint, a0, a1, FACE - .05, FACE + .015, z, z + .035)
        beam(granite, t0, t1, .1, FACE + .16, top - 1.95, top - 1.68); beam(steel, t0, t1, .3, FACE - .12, top - 1.7, top - .3); beam(coping, t0, t1, .2, FACE + .1, top - .3, top)
        for u in mine:
            z = mid(u); spring = crown - r; k = np.linspace(0, math.pi, 12); out = [(u + (r + .62) * math.cos(q), spring + (r + .62) * math.sin(q)) for q in k]; inn = [(u + r * math.cos(q), spring + r * math.sin(q)) for q in k]
            for j in range(11):                                                                                                                 # voussoirs
                q = Polygon([out[j], out[j + 1], inn[j + 1], inn[j]]).buffer(-.02).intersection(rect(u - 4, z - .4, u + 4, top - 1.97))
                if q.area > .02: W.relief(stone2, q, FACE + .07, FACE - .2)
            W.relief(stone2, Polygon([(u - .24, crown - .03), (u + .24, crown - .03), (u + .3, top - 1.96), (u - .3, top - 1.96)]), FACE + .15, FACE - .2)      # the keystone
            W.relief(glow, arch(u, z - .4, crown, r + .05), .5, .12)
            for e in (-.52, .52): W.relief(frame, rect(u + e - .05, z - .1, u + e + .05, crown).intersection(arch(u, z - .3, crown, r)), .62, .45)
            head = min(max(spring, z + 2.1), crown - .5); hw = r if head <= spring else math.sqrt(max(r * r - (head - spring) ** 2, .05)); beam(frame, u - hw, u + hw, .45, .64, head - .05, head + .07)
            if spring - z > .3:
                for e in (-1, 1): beam(granite, u + e * (r + .32) - .34, u + e * (r + .32) + .34, .3, FACE + .13, spring - .32, spring)                 # what the arches spring from
            if (ARCHES.index(u) % 3) != 0 and crown - z > 2.0:
                for e in (-1, 1): beam(stone, u + e * (r + .55) / 2 - (r - .55) / 2, u + e * (r + .55) / 2 + (r - .55) / 2, .4, FACE - .1, z - .4, z + .85)      # a sill either side of the door
    for i, t in enumerate(PIERS):
        hi = TOPS[max(i - 1, 0)] + .3 if i else TOPS[0] + .3
        if i == 0: continue
        z = float(low(t, 2.4)); beam(stone2, t - .95, t + .95, .05, FACE + .4, z - .4, hi - .5); beam(granite, t - 1.05, t + 1.05, -.05, FACE + .5, hi - .5, hi)
        c = ba(t, .7); F.plan(iron, gon(*c, .55, 8), hi, hi + .7, taper=.35, about=tuple(c)); F.plan(iron, gon(*c, .11, 6), hi + .6, hi + 2.0, taper=.7, about=tuple(c)); F.plan(lamp, gon(*c, .2, 6), hi + 2.0, hi + 2.55, taper=1.35, about=tuple(c)); F.plan(iron, gon(*c, .3, 6), hi + 2.55, hi + 2.85, taper=.15, about=tuple(c))
    # west of the vaults: the plain wall behind the ticket sellers' shades, the stair down it, and the balustrade above both
    beam(stone, -23.5, -8.6, 1.7, 2.1, 3.4, 10.2); beam(coping, -23.5, -8.6, 1.6, 2.2, 10.2, 10.4); beam(steel, -23.5, -8.6, 1.85, 1.95, 10.4, 11.1)
    beam(stone, -8.8, .95, -.1, .3, 3.4, 10.1); beam(coping, -8.0, .95, -.15, .35, 10.1, 10.3); beam(steel, -8.0, .95, .05, .15, 10.3, 11.1); beam(stone, -8.8, -8.4, .3, 2.1, 3.4, 9.95)
    t0, t1, d0, d1, hi, lo = STAIR; n = 34
    for k in range(n): a0 = t0 + (t1 - t0) * k / n; z = hi - (hi - lo) * k / n; beam(p('#4c4f52'), a0, a0 + (t1 - t0) / n, .32, d1 - .08, z - .5, z)
    beam(p('#4c4f52'), t0 - .8, t0, .32, d1 - .08, hi - .4, hi)
    for k in range(9): a0 = t0 + (t1 - t0) * k / 9; z = hi - (hi - lo) * k / 9; beam(steel, a0, a0 + (t1 - t0) / 9 - .02, d1 - .1, d1 - .02, z - 1.0, z + .75)

    # ---------------------------------------------------------------- the lift: a glass tower in a steel frame, with a bridge to Princes Walk
    beam(pane, -2.75, -.05, 2.75, 5.5, 3.9, 13.7); beam(frame, -2.85, .05, 2.65, 5.6, 13.7, 13.95)
    for z in (4.0, 6.4, 8.8, 11.2): beam(frame, -2.85, .05, 2.65, 5.6, z, z + .1)
    for t in (-2.88, -.12):
        for d in (2.62, 5.4): beam(frame, t, t + .2, d, d + .2, 3.9, 13.8)
    beam(p('#101214'), -2.85, -1.0, 5.6, 5.68, 10.65, 11.15); beam(frame, -2.6, -.2, .3, 2.75, 9.85, 10.0); [beam(steel, t, t + .06, .3, 2.7, 10.0, 11.1) for t in (-2.6, -.26)]

    # ---------------------------------------------------------------- the terrace, the drops from it, and the quay
    shore = lower(); height = lambda b, a: low(*td(b, a)); paving = g('#4a4b4c'); board = g('#4b3a2c')
    ground = {'deck': None, 'steps': None, 'bed': g('#4a4a2c'), 'lawn': g('#5d6d33')}
    for t0, t1, d0, d1, kind in ZONES:
        lane = 3.6 if kind == 'deck' and t0 > 10 else 5.2 if kind == 'lawn' else d0
        for q0 in np.arange(t0, t1 - .01, 4.):
            q1 = min(q0 + 4., t1); clear = strip(q0, q1, -9, d0).intersection(shore).difference(strip(STAIR[0] - .8, STAIR[1] + .01, 0, STAIR[3] + .01))
            bits = [(paving, clear.intersection(strip(q0, q1, -9, min(lane, 4.0)))), (paving, clear.intersection(strip(q0, q1, 4.0, lane)) if lane > 4 else None), (board if kind == 'deck' else ground[kind] or paving, clear.intersection(strip(q0, q1, lane, d0)) if lane < d0 else None)]
            for m, q in bits:
                if q is None or q.is_empty: continue
                solid(m, q, -.5, height)
            if d1 > d0 and kind != 'steps': solid(ground[kind], strip(q0, q1, d0, d1).intersection(shore), -.5, lambda b, a: low(td(b, a)[0], np.minimum(td(b, a)[1], ZONES[0][2] * 9)))
        if kind == 'steps':
            z0, z1 = float(terrace((t0 + t1) / 2)), QUAY; n = round((z0 - z1) / .165)
            for k in range(n): beam(p('#55585a'), t0, t1, d0 + (d1 - d0) * k / n, d0 + (d1 - d0) * (k + 1) / n, 0., z0 - (z0 - z1) * k / n)
        if kind == 'deck' and t0 > 10:                                                                                                       # a box of boards round the drinkers, over a concrete wall
            z = float(terrace((t0 + t1) / 2)); beam(granite, t0, t1, d0 - .1, d0 + .15, 0., z - .5)
            for a0, a1 in ((t0 + .3, t0 + 6.6), (t1 - 7.4, t1 - .2)) if t1 - t0 > 10 else ((t0 + .2, t1 - .2),): beam(timber, a0, a1, d0 - .05, d0 + .25, z - .45, z + 1.15); beam(timber2, a0, a1, d0 - .1, d0 + .3, z + 1.15, z + 1.23)
            [beam(iron, t, t + .08, d0 - .1, d0, z, z + 1.1) for t in np.arange(t0 + 7, t1 - 7, 1.6)]; beam(iron, t0, t1, d0 - .1, d0, z + 1.05, z + 1.12)
        elif kind == 'deck': beam(granite, t0 + 1.5, t1, d0 - .1, d0 + .15, 0., 4.05); beam(iron, t0 + 1.5, t1, d0 - .1, d0 - .02, 5.1, 5.17); [beam(iron, t, t + .07, d0 - .1, d0 - .03, 4.05, 5.1) for t in np.arange(t0 + 1.6, t1, 1.8)]
        elif kind != 'steps' and t0 < 126: beam(granite, t0, min(t1, 126), d1 - .02, d1 + .3, .5, 1.5)                                                       # the kerb you can sit on, under the planting
    quay = shore.difference(union_all([strip(t0, t1, -9, d1) for t0, t1, _, d1, _ in ZONES])); edge = LineString(RIVER).buffer(.55).intersection(quay); solid(g('#605d58'), quay.difference(edge), -.5, QUAY); solid(g('#7d7a72'), edge, -2.5, QUAY + .08)
    for (b0, a0), (b1, a1) in zip(RIVER, RIVER[1:]):                                                                                     # sheet piles, and bollards to tie up to
        L = math.hypot(b1 - b0, a1 - a0); e = np.array([b1 - b0, a1 - a0]) / L; w = F.wall(b0, a0, math.degrees(math.atan2(e[1], -e[0])))
        for u in np.arange(.4, L - .4, 1.1):
            if td(*(np.array([b0, a0]) + e * u))[0] < 171: w.box(p('#3a332b'), u, u + .55, -2.5, .85, -.05, .12)
        for u in np.arange(5., L - 2, 11.):
            c = np.array([b0, a0]) + e * u + np.array([e[1], -e[0]]) * -.8
            if shore.contains(Point(c)): F.plan(white, gon(*c, .17, 6), QUAY, QUAY + .5, taper=1.25, about=tuple(c))
    # ---------------------------------------------------------------- shades, the two service bars, tables
    def shade(b, a, h, m, z0, z1, posts=True, turn=0.):
        """A square shade with a peak, its sides along the wall's."""
        k = U * math.cos(turn) + N * math.sin(turn), N * math.cos(turn) - U * math.sin(turn); hw, hd = h if isinstance(h, tuple) else (h, h); c = np.array([b, a]); q = [tuple(c + k[0] * hw * x + k[1] * hd * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F.plan(m, q, z0 - .22, z0); F.plan(m, q, z0, z1, taper=.05, about=(b, a))
        if posts: z = float(low(*td(b, a))); [F.plan(iron, gon(b + (x - b) * .92, a + (y - a) * .92, .06, 4), z, z0 - .1) for x, y in q]
    for b, a, h in ((-109.2, -65.6, 2.1), (-105.2, -67.0, 2.1), (-101.7, -67.5, 1.6), (-110.3, -69.7, 2.1), (-106.2, -70.9, 2.1)): shade(b, a, h, green, 6.5, 7.6)
    shade(-88.3, -69.9, 2.15, teal, 5.8, 6.7); shade(-79.1, -74.5, 2.3, teal, 6.5, 7.4); shade(-74.3, -76.7, 2.9, white, 6.9, 7.8); shade(-75.7, -81.6, (2.7, 2.0), white, 6.9, 7.7); shade(-69.2, -78.3, 2.2, teal, 5.9, 7.0)
    def bar(t0, t1, d0, d1, z, top):
        """A steel counter under a flat steel roof on posts."""
        beam(iron, t0 + .3, t1 - .3, d0 + .3, d1 - .3, z, z + 1.0); beam(white, t0 + .2, t1 - .2, d0 + .2, d1 - .2, z + 1.0, z + 1.07); beam(p('#8f9496'), t0, t1, d0, d1, top - .5, top); [beam(iron, t, t + .12, d, d + .12, z, top - .5) for t in (t0 + .5, t1 - .6) for d in (d0 + .5, d1 - .6)]
    t, d = td(-62.9, -81.6); bar(t - 1.9, t + 1.9, d - 1.5, d + 1.5, 3.5, 6.1)
    for b, a, hw, hd, top in ((-24.4, -90.3, 1.9, 1.9, 6.0), (-10.8, -94.5, 3.7, 2.2, 5.95), (-2.6, -98.4, 1.1, 2.2, 5.6)): t, d = td(b, a); bar(t - hw, t + hw, d - hd, d + hd, 2.95, top)
    t0, d0 = td(-22.5, -92.6); t1, d1 = td(-14.5, -95.0); beam(white, t0, t1, min(d0, d1) - .5, max(d0, d1) + .5, 5.5, 5.62); beam(timber, t0, t1, d0 - .3, d0 + .3, 2.95, 4.0); [beam(iron, x, x + .1, d0 - .05, d0 + .05, 3, 5.5) for x in np.linspace(t0 + .1, t1 - .2, 4)]
    for t, d in tables():
        z = float(low(t, d)); beam(timber, t - .9, t + .9, d - .4, d + .4, z + .7, z + .76); [beam(iron, x - .05, x + .05, d - .3, d + .3, z, z + .7) for x in (t - .6, t + .6)]; [beam(timber2, t - .9, t + .9, d + e - .14, d + e + .14, z + .42, z + .47) for e in (-.72, .72)]
    for t in (33.5, 40, 47): c = ba(t, 5.2); z = float(low(t, 5.2)); F.plan(iron, gon(*c, .05, 4), z, z + 2.4); F.plan(dark, gon(*c, 1.9, 4), z + 2.3, z + 3.0, taper=.05, about=tuple(c))
    # ---------------------------------------------------------------- above: Red Centre, Konstantin Dimopoulos's red reeds, and the oval building (see Estimates)
    red = p('#a3231c'); rng = np.random.default_rng(9)
    for _ in range(70):
        r, k = 1.7 * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi); b, a = -64 + r * math.cos(k), -56 + r * math.sin(k) * .7; z = float(bank(b, a)); h = rng.uniform(6, 9.5); lean = rng.uniform(.02, .11)
        red.beam(F.O + F.B * b + F.A * a + np.array([0, 0, z - .2]), F.O + F.B * (b + math.cos(k) * h * lean) + F.A * (a + math.sin(k) * h * lean) + np.array([0, 0, z + h]), np.array([1., 0, 0]), .07, .07)
    ov = Polygon(OVAL); z = float(bank(-17.5, -71)); F.extrude(p('#3d4548', GLASS), ov.buffer(-.5), z - .5, z + 2.9); F.extrude(p('#77736a'), ov, z + 2.9, z + 3.25)
    return p.models('Federation Wharf') + g.models('Federation Wharf', 'Ground')
