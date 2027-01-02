"""Melbourne's two high river crossings, for the bake: their deck heights and the towers no footprint holds. And, below them,
the entrance to Luna Park with the Scenic Railway round it, painted, with its own note on sources. The classical
landmarks have files of their own: cities/melbourne_shrine.py, melbourne_government_house.py, melbourne_parliament.py and
melbourne_exhibition.py; so have the buildings that stand round them, in melbourne_museum.py, melbourne_cathedral.py and
melbourne_spring_street.py; and Flinders Street Station and the State Library, in melbourne_station.py and melbourne_library.py;
and St Paul's Cathedral and Federation Square, in melbourne_st_pauls.py and melbourne_federation_square.py; and Federation Wharf with the Princes Walk Vaults, in melbourne_federation_wharf.py;
and the Arts Centre with its spire, and Hamer Hall, in melbourne_arts_centre.py; and Forum Melbourne, in melbourne_forum.py;
and the Regent Theatre and Her Majesty's, in melbourne_regent.py and melbourne_her_majestys.py, the Princess, in melbourne_princess.py, the Comedy, in melbourne_comedy.py,
the Athenaeum, in melbourne_athenaeum.py, the Capitol, in melbourne_capitol.py, and the Palais at St Kilda, in melbourne_palais.py; AC/DC Lane's warehouse, in melbourne_acdc_lane.py; and Chinatown's four gates, in melbourne_chinatown_gates.py, with the archway, lions and statue of Cohen Place, in melbourne_cohen_place.py, and four old buildings of Little Bourke Street, in melbourne_little_bourke.py, with the Mission of the Epiphany, in melbourne_epiphany.py, and the Chinese Museum and the Tianjin Gardens, in melbourne_chinese_museum.py;
and the buildings of Trinity College, in melbourne_trinity.py; and the row across Flinders Street from the station, in melbourne_flinders.py; and the barque Polly Woodside, in melbourne_polly_woodside.py, with the cargo sheds round her
dock, in melbourne_south_wharf.py, and the Convention Centre, its hotel and the Exhibition Centre, in melbourne_convention_centre.py and melbourne_exhibition_centre.py; and the National Gallery of Victoria, in melbourne_ngv.py;
and the classical and art deco buildings on the city's corners, gathered by melbourne_corners.py.

OpenStreetMap gives the decks' lines and no heights, and Melbourne has no LiDAR in the bake, so cities/melbourne.py's DECKS
come from here: a profile along each bridge's line, from published clearances, given to the bake as a chain of small circles
(tools/bake/bake.py lifts a deck within each to its height). The towers are drawn by hand as MODELS, being in neither the
council's footprints nor OpenStreetMap's buildings:

  West Gate Bridge (1978): 2,582.6 m long, a 336 m main span with 58 m clearance under it, a steel box girder 4 m deep whose
    top the council's footprints put at 61.5 m AHD; two 102 m steel pylons on the median, 168 m either side of mid-span, each
    with five backstays and seven forestays in a semi-fan (Austroads; Structurae; Museums Victoria).
  Bolte Bridge (1999): twin concrete box girders over two 173 m spans and two 72 m side spans, 490 m in all, about 25 m clear
    of the water, the council's footprint topping out at 34.5 m; two free-standing 140 m towers at mid-river, one each side
    of the roadway, joined to nothing (Wikipedia; Denton Corker Marshall).

Lines are OpenStreetMap's carriageways, simplified; plan positions of the towers are OpenStreetMap's.
"""
import numpy as np
from geo import fwd, inv

# (lat, lon) along one carriageway, and the point across the river its profile is measured from
WEST_GATE = [(-37.83314, 144.9131), (-37.83343, 144.91224), (-37.83369, 144.91113), (-37.83385, 144.91001), (-37.8339, 144.90887), (-37.83388, 144.90806),
             (-37.83378, 144.907), (-37.83365, 144.90625), (-37.83324, 144.90475), (-37.83298, 144.90407), (-37.83267, 144.9034), (-37.83235, 144.90282),
             (-37.82848, 144.89627), (-37.82745, 144.89441), (-37.82708, 144.89368), (-37.82656, 144.89243), (-37.82609, 144.89102), (-37.82573, 144.88957),
             (-37.82548, 144.8881)]
WEST_GATE_MID = (-37.82987, 144.89878)          # mid-span, between the carriageways' crossings of the Yarra
# deck height (m AHD) by distance from mid-span, negative toward Port Melbourne: level over the main span, falling 11 m to the
# ends of the steel girder (424 m) and on down the concrete approaches to the ground at each end
WEST_GATE_DECK = [(-1500, 5), (-424, 50), (-168, 61), (168, 61), (424, 50), (1150, 10)]
BOLTE = [(-37.81669, 144.93336), (-37.82177, 144.93148)]
BOLTE_MID = (-37.81942, 144.93226)              # between the towers, over the central pier
BOLTE_DECK = [(-460, 7), (-245, 11), (-60, 33), (60, 33), (245, 11), (460, 7)]
BOLTE_TOWERS = [(-37.81936, 144.93201), (-37.81947, 144.93251)]


def line(ll):
    """The line as local metres, with its length so far at each point."""
    p = np.column_stack(fwd([b for a, b in ll], [a for a, b in ll])).astype('f8'); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    return p, s


def at(p, s, d):
    """The point d metres along the line, carried straight on past its ends, and the direction there."""
    k = int(np.clip(np.searchsorted(s, d) - 1, 0, len(s) - 2)); u = (p[k + 1] - p[k]) / (s[k + 1] - s[k])
    return p[k] + u * (d - s[k]), u


def chain(ll, mid, prof, step=20.0, r=45.0):
    """DECKS entries (lat, lon, radius, height) every `step` metres along the line, heights from the profile (distance from
    mid-span, negative toward the line's first point). Each circle lifts a deck to its full height within 0.65 r, so a
    carriageway 15 m off the line stays inside the nearest one."""
    p, s = line(ll); s0 = middle(p, s, mid); out = []
    for d in np.arange(prof[0][0], prof[-1][0] + step / 2, step):
        q, _ = at(p, s, s0 + d); z = float(np.interp(d, [a for a, b in prof], [b for a, b in prof]))
        lon, lat = inv(q[0], q[1]); out.append((float(lat), float(lon), r, z))
    return out


def middle(p, s, mid):
    """How far along the line the point nearest mid lies."""
    m = np.array(fwd(mid[1], mid[0]), 'f8'); d = np.arange(0, s[-1], 1.0)
    return float(d[np.argmin([np.hypot(*(at(p, s, x)[0] - m)) for x in d])])


def decks(): return chain(WEST_GATE, WEST_GATE_MID, WEST_GATE_DECK) + chain(BOLTE, BOLTE_MID, BOLTE_DECK)


class Mesh:
    def __init__(s): s.v, s.f, s.n = [], [], 0
    def solid(s, lo, hi):
        """A closed solid between two rings of four corners (bottom and top, same order), faces turned outward."""
        v = np.concatenate([np.asarray(lo, 'f8'), np.asarray(hi, 'f8')]); c = v.mean(0)
        f = [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7]]
        f = np.array(f); A, B, C = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        out = np.einsum('ij,ij->i', np.cross(B - A, C - A), (A + B + C) / 3 - c) < 0
        f[out] = f[out][:, ::-1]; s.v.append(v); s.f.append(f + s.n); s.n += 8
    def column(s, x, n, z0, z1, a0, b0, a1, b1, u=(1.0, 0.0)):
        """A tapering box centred on (x, n): a0 by b0 at z0 to a1 by b1 at z1, a along u."""
        u = np.asarray(u, 'f8'); u = u / np.hypot(*u); w = np.array([-u[1], u[0]])
        ring = lambda a, b, z: [np.r_[np.array([x, n]) + u * i * a / 2 + w * j * b / 2, z] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.solid(ring(a0, b0, z0), ring(a1, b1, z1))
    def beam(s, a, b, wd):
        """A square bar wd wide from point a to point b."""
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = (b - a) / np.linalg.norm(b - a)
        q = np.cross(e, [0, 0, 1.]); q = q / np.linalg.norm(q) if np.linalg.norm(q) > 1e-6 else np.array([1., 0, 0]); r = np.cross(q, e)
        ring = lambda c: [c + (q * i + r * j) * wd / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.solid(ring(a), ring(b))
    def arrays(s): return np.concatenate(s.v), np.concatenate(s.f).astype('i4')


def west_gate():
    p, s = line(WEST_GATE); m = np.array(fwd(WEST_GATE_MID[1], WEST_GATE_MID[0]), 'f8'); u = at(p, s, middle(p, s, WEST_GATE_MID))[1]
    deck = lambda d: float(np.interp(abs(d), [0, 168, 424], [61, 61, 50]))
    M = Mesh()
    for side in (-1, 1):
        c = m + u * side * 168            # the pylon, on the median
        M.column(*c, -3, 57, 9, 18, 8, 16, u)            # the pier under the girder
        M.column(*c, 57, 102, 5, 3.2, 3, 2.2, u)         # the steel pylon above it
        for j, d in enumerate(np.linspace(22, 162, 7)):   # forestays, toward mid-span
            M.beam(np.r_[c, 78 + 3.4 * j], np.r_[c - u * side * d, deck(side * 168 - side * d) + 0.5], 0.55)
        for j, d in enumerate(np.linspace(22, 130, 5)):   # backstays, over the side span
            M.beam(np.r_[c, 82 + 4 * j], np.r_[c + u * side * d, deck(side * 168 + side * d) + 0.5], 0.55)
    v, f = M.arrays(); return [('West Gate Bridge', 'Bridge', v, f, 'structure', 9)]


def bolte():
    M = Mesh(); p, s = line(BOLTE); u = (p[-1] - p[0]) / s[-1]
    for lat, lon in BOLTE_TOWERS:
        x, n = (float(v) for v in fwd(lon, lat)); M.column(x, n, -2, 140, 6, 6, 3.4, 3.4, u)
    v, f = M.arrays(); return [('Bolte Bridge towers', 'Bridge', v, f, 'structure', 9)]


# ------------------------------------------------------------------ Luna Park
# The entrance at St Kilda: Mr Moon between the two towers, as restored in 1999 and repainted in 2022, and the Scenic Railway
# round the park behind it. Painted pieces, one for each colour (cities/painted.py). Measures are metres in the face's own
# frame: u to the right of someone looking at it, w above the forecourt, d out toward them from the line through the towers.
#
# Measured or published:
#   place and facing  OpenStreetMap's main entrance on the park's wall (node 154035025), where the wall runs at 69 degrees;
#                     Vicmap's orthophoto shows the two towers' roofs 12.7 m apart on a line at 68 degrees. So the face looks
#                     along 338 degrees, north-north-west over the forecourt. (The orthophoto leans tall things some 8 m to
#                     the east here: it gives the spacing and the bearing, OpenStreetMap the place.)
#   Scenic Railway    967 m of track round the park twice, 16 m at its highest (the park's own page); the outer circuit's
#                     line is OpenStreetMap's, 470 m round. White-painted timber.
#   colours           red, yellow, light and dark blue and white on the arch and towers: so the Victorian Heritage Register's
#                     entry (H0938) is quoted as saying. Its pages refuse automated reading, so its words reached this file
#                     second hand, through search results, and want checking against the register before anyone cites them.
# Nothing gives the size of today's entrance. No measure of it was found in the register's entry or anywhere else, and the
# "35-foot diameter" of the 1912 face (eMelbourne) is wider than the 8.4 m the orthophoto leaves between the piers. So every
# level here is read off photographs, scaled by the towers' spacing, and good to about a metre: the piers, the cornice, the
# pavilions' eaves, the domes and poles, the face and its mouth. The photographs are on Wikimedia Commons: "Melbourne's Luna
# Park entrance at night" (2008), "Melbourne Luna Park at Dusk" (2011), "Entrance to Melbourne's Luna Park 2014" and "Luna
# Park entrance - St. Kilda". Colours are matched to them by eye, the face as repainted in 2022: pale ivory, black brows, blue
# eyes. The railway's heights along its circuit are a likeness, not a survey; where it passes the entrance it is set to the
# cornice, as it looks.
LUNA = (144.9767798, -37.8672451, 338.0)     # the main entrance on the park's wall in OpenStreetMap (lon, lat); the bearing the face looks along
LUNA_OUT = 3.0                               # the towers' line stands this far in front of that point, clear of the railway behind
LUNA_GROUND = 5.2                            # the forecourt, in Vicmap's 10 m elevation model
LUNA_TOWERS, LUNA_PIER = 12.7, 4.3           # between the towers' centres; a pier's width, the face filling the gap between the piers
MOON_TOP, MOON_DEPTH, MOON_BACK = 8.9, 1.7, 1.0     # the crown of the face, how far it swells, and the plane it swells from
# levels above the forecourt: top of the red piers, of their frieze and cap, the main cornice, the pavilions' eaves, the domes, the poles
LUNA_LEVELS = dict(pier=5.0, frieze=5.7, cap=6.2, cornice=13.3, eave=17.0, dome=20.9, pole=26.0)
LUNA_PAINT = dict(red='#c8211d', maroon='#8e1016', frieze='#eecb36', white='#f1efe6', sky='#aad0ea', royal='#2a62a8', yellow='#eacb2c', field='#16141b',
                  ray='#f0cf2e', flame='#e2792b', bulb='#ffb648', zinc='#8a9097', ivory='#ebe3cf', fold='#8e9094', brow='#1d1a1c', cobalt='#0d58a6', pupil='#0c0c10',
                  lip='#c81f1c', tooth='#f7f4ea', glass='#fff6dc', dark='#1c1719', letter='#e4553a', cream='#f3e6b4', poster='#27407e', timber='#eeece4')
# the Scenic Railway's outer circuit (OpenStreetMap way 302587792, simplified), from the station north to the entrance and round;
# and the height of its deck above the ground by distance along it, a likeness and not a survey: the lift up to the entrance, the
# first drop beyond it, low past the station
SCENIC = [(-37.868108, 144.976283), (-37.867324, 144.976689), (-37.867287, 144.976728), (-37.867255, 144.976795), (-37.867248, 144.97686), (-37.867275, 144.976949),
          (-37.867333, 144.977008), (-37.867913, 144.977479), (-37.867948, 144.977495), (-37.868005, 144.977502), (-37.868057, 144.977481), (-37.868106, 144.977429),
          (-37.868799, 144.976235), (-37.868813, 144.976174), (-37.86881, 144.97612), (-37.868785, 144.976055), (-37.868763, 144.976032), (-37.868707, 144.976005),
          (-37.868653, 144.976009), (-37.868447, 144.976103), (-37.868201, 144.976231), (-37.86817, 144.976248)]
SCENIC_DECK = [(0, 5.0), (40, 8.5), (95, 12.2), (125, 12.2), (160, 5.5), (205, 10.0), (245, 5.0), (285, 8.5), (330, 4.5), (375, 7.5), (420, 4.5), (470, 5.0)]


def moon_face(u, w):
    """How far Mr Moon stands out at (u, w): a half cylinder to the eyes and a dome above, the nose and brows raised on it."""
    half = (LUNA_TOWERS - LUNA_PIER) / 2; mid = MOON_TOP - half
    u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); bump = lambda cu, cw, a, b, h: h * np.sqrt(np.clip(1 - ((u - cu) / a) ** 2 - ((w - cw) / b) ** 2, 0, 1))
    head = MOON_DEPTH * np.sqrt(np.clip(1 - (u / (half + .05)) ** 2 - (np.maximum(w - mid, 0) / (half + .05)) ** 2, 0, 1))
    return MOON_BACK + head + bump(0, 4.3, .8, 1.15, 1.0) + bump(0, 5.3, .42, 1.3, .45) + bump(-1.9, 6.75, 1.6, .7, .28) + bump(1.9, 6.75, 1.6, .7, .28)


def luna_park():
    import math
    from shapely.geometry import Polygon, LineString, box
    from shapely import union_all
    from cities.painted import Paint, Wall, ellipse, DARK
    lon, lat, bearing = LUNA; W = Wall(lon, lat, bearing, LUNA_GROUND).moved(d=LUNA_OUT); p = Paint(); C = lambda k, light=None: p(LUNA_PAINT[k], light); Z = LUNA_LEVELS
    S, h = LUNA_TOWERS / 2, LUNA_PIER / 2; g = S - h                                   # the gap's half width
    sq = lambda a, c=(0, 0): [(c[0] - a, c[1] - a), (c[0] + a, c[1] - a), (c[0] + a, c[1] + a), (c[0] - a, c[1] + a)]
    sym = lambda right: Polygon(right + [(-u, w) for u, w in right[::-1]])            # an outline from its right half, crown first
    arch = lambda u, w, a, t, n=7: Polygon([(u - a, w), (u + a, w)] + [(u + a * math.cos(q), w + t - a + a * math.sin(q)) for q in np.linspace(0, np.pi, n)])
    keyhole = lambda a, w0, w1: sym([(0, w1), (.5 * a, w1 - .35 * a), (.98 * a, w1 - .95 * a), (1.12 * a, w1 - 1.6 * a), (a, w1 - 2.1 * a), (a, w0)])
    # ---- the two towers: a red pier, the stage with its lattice panel, an open pavilion, its eave and onion dome
    for side in (-1, 1):
        T = W.moved(u=side * S); hs, hp = 1.7, 1.5
        T.prism(C('red'), sq(h), -1.0, Z['pier']); T.prism(C('maroon'), sq(h + .08), -1.0, .9); T.prism(C('frieze'), sq(h + .1), Z['pier'], Z['frieze']); T.prism(C('white'), sq(h + .25), Z['frieze'], Z['cap'])
        T.box(C('yellow'), -1.2, 1.2, 1.3, 4.4, h - .2, h + .1); T.box(C('poster'), -1.0, 1.0, 1.5, 4.2, h - .2, h + .2)
        T.prism(C('sky'), sq(hs), Z['cap'], Z['cornice']); T.prism(C('sky'), sq(hp), Z['cornice'], Z['eave'])
        for F in (T.moved(turn=90 * k) for k in range(4)):
            F.relief(C('red'), keyhole(1.05, Z['cap'] + .5, Z['cornice'] - .6), hs + .1, hs - .2); F.relief(C('royal'), keyhole(.9, Z['cap'] + .65, Z['cornice'] - .82), hs + .2, hs - .2)
            for u in (-1.5, 1.5): F.box(C('yellow', True), u - .16, u + .16, Z['cap'], Z['cornice'] - .2, hs - .2, hs + .14)
            F.relief(C('yellow', True), arch(0, Z['cornice'] + .5, 1.05, 2.5), hp + .1, hp - .2); F.relief(C('dark', DARK), arch(0, Z['cornice'] + .5, .78, 2.15), hp + .2, hp - .2)
            F.box(C('white'), -.9, .9, Z['cornice'] + .5, Z['cornice'] + 1.25, hp - .1, hp + .32); F.box(C('red'), -.95, .95, Z['cornice'] + 1.25, Z['cornice'] + 1.37, hp - .1, hp + .36)
        T.prism(C('white'), sq(2.8), Z['eave'], Z['eave'] + .22); T.prism(C('bulb', True), sq(2.9), Z['eave'] + .08, Z['eave'] + .18); T.prism(C('red'), sq(2.86), Z['eave'] + .22, Z['eave'] + .36)
        dome = [(Z['eave'] + .36, 1.75), (Z['eave'] + .9, 2.2), (Z['eave'] + 1.5, 2.3), (Z['eave'] + 2.2, 1.9), (Z['eave'] + 2.9, 1.15), (Z['eave'] + 3.5, .55), (Z['dome'], .2)]
        for (z0, a0), (z1, a1) in zip(dome, dome[1:]): T.prism(C('zinc'), sq(a0), z0, z1, taper=a1 / a0)
        T.prism(C('zinc'), sq(.3), Z['dome'], Z['dome'] + .6); T.prism(C('white'), sq(.09), Z['dome'] + .6, Z['pole'])
    # ---- between them: the white arch over a black field, the rays fanning across it from Mr Moon's crown
    mid = MOON_TOP - g
    W.box(C('white'), -g - .45, g + .45, Z['cap'] - .2, Z['cornice'], -.6, 1.2); W.box(C('dark', DARK), -g, g, -1.0, Z['cap'] - .2, -.6, .7)
    field = sym([(0, 12.7), (1.2, 12.6), (2.4, 12.3), (3.3, 11.6), (3.9, 10.6), (4.0, 9.6), (3.75, 9.2), (3.75, 8.0), (g, 8.0), (g, Z['cap'] - .2)])
    W.relief(C('field', DARK), field, 1.32, 1.0)
    for e in (-1, 1):
        sp = Polygon([(e * (g + .3), 13.05), (e * 2.6, 13.05), (e * 3.7, 12.1), (e * (g + .3), 10.7)]); W.relief(C('red'), sp, 1.32, 1.0); W.relief(C('royal'), sp.buffer(-.16, join_style='mitre'), 1.44, 1.0)
    inside = field.buffer(-.2); flames, rays = [], []
    for t in np.radians(np.linspace(6, 174, 23)):
        c, k = math.cos(t), math.sin(t); b = np.array([(g + .1) * c, mid + (g + .1) * k]); seg = LineString([b, b + np.array([c, k]) * 12]).intersection(inside)
        if seg.geom_type != 'LineString' or seg.is_empty: continue
        tip = np.array(seg.coords[-1]); m = b + (tip - b) * .36; n = np.array([-k, c]) * .3
        flames.append(Polygon([b - n, b + n, m + n * .64, m - n * .64])); rays.append(Polygon([m - n * .64, m + n * .64, tip]))
    W.relief(C('flame', True), union_all(flames).intersection(inside), 1.44, 1.1); W.relief(C('ray', True), union_all(rays).intersection(inside), 1.44, 1.1)
    # ---- the main cornice, its row of bulbs, and the sign standing on it
    W.box(C('white'), -S - h - .55, S + h + .55, Z['cornice'] - .18, Z['cornice'], -h - .25, h + .6); W.box(C('red'), -S - h - .7, S + h + .7, Z['cornice'], Z['cornice'] + .45, -h - .4, h + .75)
    W.box(C('bulb', True), -S - h - .78, S + h + .78, Z['cornice'] + .15, Z['cornice'] + .3, -h - .48, h + .83)
    top = Z['cornice'] + .45; W.relief(C('red', True), ellipse(0, top + 1.2, 3.0, 1.2, 28), 1.3, .9); W.relief(C('cream'), ellipse(0, top + 1.2, 2.75, .98, 28), 1.42, .9)
    script = {'L': [[(.16, 1), (.05, 0), (.55, 0)]], 'u': [[(0, .55), (0, .12), (.12, 0), (.3, 0), (.42, .15), (.42, .55)], [(.42, .15), (.42, 0)]], 'n': [[(0, 0), (0, .55)], [(0, .4), (.14, .55), (.3, .55), (.42, .4), (.42, 0)]],
              'a': [[(.42, .55), (.42, 0)], [(.42, .42), (.3, .55), (.12, .55), (0, .4), (0, .15), (.12, 0), (.3, 0), (.42, .13)]], 'P': [[(0, 0), (0, 1), (.4, 1), (.55, .86), (.55, .62), (.4, .48), (0, .48)]],
              'r': [[(0, 0), (0, .55)], [(0, .38), (.14, .55), (.32, .55)]], 'k': [[(0, 0), (0, 1)], [(.38, .55), (0, .22)], [(.12, .32), (.4, 0)]], ' ': []}
    wide = {'L': .6, 'u': .5, 'n': .5, 'a': .5, ' ': .28, 'P': .62, 'r': .4, 'k': .45}; k = .98; x = -k * (sum(wide[c] for c in 'Luna Park') + .1 * 8) / 2
    for ch in 'Luna Park':
        for st in script[ch]: W.relief(C('letter', True), LineString([(x + k * (a + .18 * b), top + .75 + k * b) for a, b in st]).buffer(.075, cap_style='square', join_style='mitre'), 1.54, 1.3)
        x += k * (wide[ch] + .1)
    for e in (-1, 1):                                                                  # the lattice quadrants either side of the sign
        q = (e * (S - 1.5), top); W.relief(C('white'), ellipse(*q, 1.95, 1.75, 16, 90 if e > 0 else 0, 180 if e > 0 else 90), 1.1, .8); W.relief(C('royal'), ellipse(*q, 1.65, 1.45, 16, 90 if e > 0 else 0, 180 if e > 0 else 90), 1.22, .8)
    # ---- Mr Moon, everything on him following his surface
    F = moon_face; on = lambda lift: (lambda u, w: F(u, w) + lift); G = .55
    span = lambda a, b, n=17: [(u, b * (1 - abs(u / a) ** 2.4) ** (1 / 2.4)) for u in np.linspace(-a, a, n)]
    gape = Polygon([(-2.65, -1.0)] + span(2.65, 2.8) + [(2.65, -1.0)]); lips = Polygon([(-3.05, -1.0)] + span(3.05, 3.55) + [(3.05, -1.0)]).difference(gape)
    skin = union_all([box(-g, -1.0, g, mid), ellipse(0, mid, g, g, 40)]).difference(gape)
    W.relief(C('ivory'), skin, F, MOON_BACK - .3, G, mirror=True); W.relief(C('lip'), lips, on(.22), on(-.3), G, mirror=True)
    W.box(C('dark', DARK), -2.8, 2.8, -1.0, 3.2, MOON_BACK - .3, MOON_BACK + .5)
    for i in range(-8, 9):                                                             # seventeen upper teeth
        u = i * .26; w = 2.8 * (1 - abs(u / 2.65) ** 2.4) ** (1 / 2.4); d = float(F(u, w)); W.relief(C('tooth', True), box(u - .11, w - .36, u + .11, w + .06), d + .14, d - .25)
    for e in (-1, 1):
        W.relief(C('fold'), LineString([(e * .85, 4.3), (e * 1.8, 4.75), (e * 2.9, 4.35), (e * 3.45, 3.2), (e * 3.62, 1.5), (e * 3.65, -.5)]).buffer(.11, quad_segs=2), on(.12), on(-.2), G)
        W.relief(C('brow'), LineString([(e * .5, 6.45), (e * 1.1, 7.15), (e * 1.9, 7.45), (e * 2.7, 7.2), (e * 3.2, 6.7)]).buffer(.2, quad_segs=2), on(.12), on(-.2), G)
        eye = ellipse(e * 1.62, 5.75, .92, .43, 16); W.relief(C('glass', True), eye, on(.12), on(-.2), G)
        W.relief(C('brow'), ellipse(e * 1.62, 5.8, 1.02, .53, 16).difference(ellipse(e * 1.62, 5.6, 1.25, .53, 16)), on(.24), on(-.2), G)
        W.relief(C('cobalt', True), ellipse(e * 1.62, 5.75, .34, .34, 12), on(.24), on(-.2), G); W.relief(C('pupil'), ellipse(e * 1.62, 5.75, .15, .15, 8), on(.36), on(-.2), G)
    scenic_railway(p, W)
    return p.models('Luna Park')


def scenic_railway(p, W):
    """The Scenic Railway as a white trestle: a deck on pairs of posts, braced along its outer side, round the outer circuit,
    dark at night but for the bulbs along its rails.
    Behind the entrance it stands off the towers' backs, as the real one runs between them."""
    from cities.painted import UP, LIT, DARK
    m, rail = p(LUNA_PAINT['timber'], DARK), p(LUNA_PAINT['glass'], LIT); q, s = line(SCENIC + SCENIC[:1]); L = s[-1]; n = int(round(L / 6)); bents = []
    for d in np.linspace(0, L, n, endpoint=False):
        c, t = at(q, s, d); side = np.array([t[1], -t[0]])
        z = LUNA_GROUND + float(np.interp(d * 470 / L, [a for a, b in SCENIC_DECK], [b for a, b in SCENIC_DECK]))
        back = (np.r_[c, 0] - W.O) @ W.N; along = (np.r_[c, 0] - W.O) @ W.U                 # where this bent is in the face's frame
        if abs(along) < LUNA_TOWERS / 2 + LUNA_PIER and back > -LUNA_PIER / 2 - 2.2: c = c - W.N[:2] * (back + LUNA_PIER / 2 + 2.2)
        bents.append((c, side, z))
    for (c, e, z), (c1, e1, z1) in zip(bents, bents[1:] + bents[:1]):
        a, b = np.r_[c, z], np.r_[c1, z1]; m.beam(a, b, UP, .4, 3.2)                        # the deck
        for k in (-1.5, 1.5):
            m.beam(np.r_[c + e * k, LUNA_GROUND - 1.0], np.r_[c + e * k, z], np.r_[e, 0], .32, .32)                     # a post either side
            rail.beam(np.r_[c + e * k, z + 1.0], np.r_[c1 + e1 * k, z1 + 1.0], UP, .16, .16)                           # the handrail, strung with bulbs
        m.beam(np.r_[c + e * 1.5, LUNA_GROUND + .3], np.r_[c1 + e1 * 1.5, z1 - .3], np.r_[e, 0], .16, .16)             # a brace on the outer side
        m.beam(np.r_[c + e * 1.5, (LUNA_GROUND + z) / 2], np.r_[c1 + e1 * 1.5, (LUNA_GROUND + z1) / 2], UP, .16, .16)  # and a rail half way up


def landmarks():
    from cities.melbourne_shrine import shrine
    from cities.melbourne_government_house import government_house
    from cities.melbourne_parliament import parliament_house
    from cities.melbourne_exhibition import exhibition_building
    from cities.melbourne_museum import melbourne_museum
    from cities.melbourne_cathedral import cathedral
    from cities.melbourne_spring_street import spring_street
    from cities.melbourne_station import flinders_street_station
    from cities.melbourne_library import state_library
    from cities.melbourne_st_pauls import st_pauls
    from cities.melbourne_federation_square import federation_square
    from cities.melbourne_federation_wharf import federation_wharf
    from cities.melbourne_arts_centre import arts_centre, hamer_hall
    from cities.melbourne_forum import forum
    from cities.melbourne_regent import regent
    from cities.melbourne_princess import princess_theatre
    from cities.melbourne_her_majestys import her_majestys
    from cities.melbourne_chinatown_gates import chinatown_gates
    from cities.melbourne_comedy import comedy
    from cities.melbourne_athenaeum import athenaeum
    from cities.melbourne_capitol import capitol
    from cities.melbourne_palais import palais
    from cities.melbourne_acdc_lane import acdc_lane
    from cities.melbourne_epiphany import epiphany
    from cities.melbourne_cohen_place import cohen_place
    from cities.melbourne_little_bourke import little_bourke
    from cities.melbourne_chinese_museum import chinese_museum
    from cities.melbourne_trinity import trinity_college
    from cities.melbourne_flinders import flinders_street_row
    from cities.melbourne_polly_woodside import polly_woodside
    from cities.melbourne_south_wharf import south_wharf
    from cities.melbourne_convention_centre import convention_centre, pan_pacific
    from cities.melbourne_exhibition_centre import exhibition_centre
    from cities.melbourne_ngv import ngv
    from cities.melbourne_corners import corners
    return acdc_lane() + west_gate() + bolte() + luna_park() + shrine() + government_house() + parliament_house() + exhibition_building() + melbourne_museum() + cathedral() + spring_street() + flinders_street_station() + state_library() + st_pauls() + federation_square() + federation_wharf() + arts_centre() + hamer_hall() + forum() + regent() + princess_theatre() + her_majestys() + comedy() + athenaeum() + capitol() + palais() + epiphany() + chinatown_gates() + cohen_place() + little_bourke() + chinese_museum() + trinity_college() + flinders_street_row() + polly_woodside() + south_wharf() + convention_centre() + pan_pacific() + exhibition_centre() + ngv() + corners()
