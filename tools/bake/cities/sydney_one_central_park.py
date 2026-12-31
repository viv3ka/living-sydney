"""One Central Park, 28 Broadway, Chippendale (Ateliers Jean Nouvel with PTW Architects, vertical gardens by Patrick Blanc,
heliostat by Kennovations and TILT, light art by Yann Kersale; built 2010-14): two residential towers on a shared retail
podium, Central Park Mall, on the south side of Broadway facing Chippendale Green. Hand-built as painted pieces
(cities/painted.py), one for each colour and light.

What it is, from the outside: a podium of shops and cinemas, glazed, banded by deep planter boxes trailing foliage, its ground
floor set back under its first floor on Broadway and the park. On it two towers of dark glass: the West tower, 16 storeys
over the podium, nearly square, and the East tower, 31 storeys over it, long north to south, its east face stepped out in three
sections that follow Broadway's turn, with deep slots between them. Every floor's slab edge carries a planter box; on the
north, east and west faces they run the full width and spill plants, and Patrick Blanc's green walls climb the glass in strips
and panels; on the south and west faces of the East tower and the south face of the West tower, balconies of pale slabs with
glass balustrades stagger from floor to floor. At the top of the East tower the cantilever reaches west over the gap: a two
storey truss box at levels 28 and 29 carrying a sky garden, with a roof plate over it at the tower's roof and an open frame
between; off its west end hangs the reflector, a tilted steel frame faced underneath with 320 fixed mirrors, over the West
tower's roof. On that roof 40 motorised heliostats track the sun and throw it up to the mirrors, which send it down into
the atrium and the park. At night the mirrors carry 2,880 LEDs (Kersale's light work).

Sources
  OpenStreetMap (fetched 2026-12 through Overpass): way 245274989 "One Central Park" (building=mixed, wikidata Q25182912) is the
    whole lot, podium and towers: SITE below (its nodes, (lon, lat)). Its building:parts are 541962534 "One Central Park
    East" (34 levels) and 541962536 "One Central Park West" (28 Broadway, 17 levels). Way 1193252277 "No 1 Gate Portal"
    (building=gate) is a small gate on Broadway's kerb at the north-east corner, not part of it.
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery, read at 10 px/m): the roofs. The West tower's roof (WEST), its two arrays
    of twenty heliostats in two rows each (HELIO), its maintenance crane and the glazed strip down its middle; the East tower's
    roof parapet in three sections stepping east to the south (EAST), with the two notches of the slots; the reflector's
    frame (REFL, 26 by 22 m) over the West tower's eastern half; the podium roof's planting between the towers. The
    photograph leans east by about 5 cm a metre of height; positions of high things are corrected for it.
  NSW 5 m elevation model (bare earth, m AHD; identify at points): Broadway's footpath 15.0 at the west corner to 16.9 at
    the east; the park side 14.5 to 17.3 (GROUND_BROADWAY, GROUND_PARK).
  Wikipedia "One Central Park": 117 m, 34 storeys above ground; 23 green walls of about 1,200 m2; plants over 50 m up; the
    cantilever from the 28th floor of the East tower; 220 reflecting panels (Architectural Record says 320, and so does the
    Good Design Award entry: 320 used).
  Architectural Record, "One Central Park" (2014): towers of 34 and 16 storeys on a shared three-storey podium; the
    cantilever 148 ft (45 m) long, on large trusses; 40 sun-tracking mirrors on the lower tower's roof, 320 fixed mirrors
    above, nine to each; 2,880 LEDs, nine to an upper mirror; green walls on the north, east and west elevations; modular
    planter boxes defining the floor lines; climbing plants on cables.
  apartments.com.au (urban.com.au), "Work begins on Australia's largest cantilever" (2012): it reaches 42 m from the
    tower's facade; four steel trusses, each two storeys (6 m) deep and 46 m long, 18 m of it beyond the building face,
    lifted to level 28 of the East tower; the reflector frame 110 t; five levels of penthouses above.
  Photographs on Wikimedia Commons, matched by eye: "(1)Central building Broadway Sydney-1" (the north faces from Broadway),
    "One Central Park 013" (from the north-west corner), "One Central Park 006" and "Sydney Architecture (12662975493)" (the
    south faces from the park), "Cantilevered Heliostat" and "One Central Park, Chippendale, Sydney 07" (the podium and
    reflector from the south), "One Central Park, Chippendale, Sydney 01" (the East tower's east and south faces from the
    south-east), "Hanging gardens of One Central Park, Sydney" and "One Central Park Sydney 001" (the cantilever from below:
    roof plate, open frame, truss box, reflector), "One Central Park from Railway Square December 2014" (the east face and
    slots from the east).

What is measured and what is read off photographs
  Published: the East tower's 117 m (from Broadway at the tower, 16.4 m AHD, to the top of its roof plant: 133.4 m AHD) and
    34 storeys; the West tower's 16 storeys over the podium; the cantilever's 42 m from the facade, its 6 m trusses at levels
    28-29, 18 m out; 40 and 320 mirrors. Plan from OpenStreetMap and the orthophoto, to about a metre.
  Read off photographs, scaled by those: the podium's levels (a tall shop floor set back under the first floor, two more
    storeys, its top 16 m over Broadway: PODIUM); floor to floor 3.2 m in the East tower (31 floors over the podium make its
    roof at 131 m AHD) and 3.0 m in the West (its roof 64 m above Broadway, the 65 m published with its parapet); the
    planter boxes (0.7 m), balconies (2.3 m deep, 3 to 6 m wide), glass set 0.6 m behind the slab edge; the green walls'
    places and extents (GREEN_WALLS); the reflector's tilt (rising about 6 m to the west); the cantilever's open frame and
    roof plate; the East tower's slots (2.5 m wide, 5 m deep).
Simplified: the glazing (sheets under 3.9 m wide and eight floors tall; the core shows in the joints between them as the
    mullions); the balustrades 0.78 m tall, not about 1.05, so the middle level drops them; the planter boxes and their
    plants as boxes of three greens; the climbing plants' cables left out; balconies' places are drawn at random (seeded) in
    the manner of the photographs, not one by one; the heliostats as square mirrors on posts; the 320 mirrors as tiles hung
    under the frame at a few angles; the atrium's water-topped skylight as a low glass box; the podium's shops as one sheet of
    glass. At night the mirrors are lit (LIT) in their own silver: the real show changes colour. Uncertain: the cantilever's
    plan (from the orthophoto, which leans), the reflector's tilt, the podium roof's layout between the towers.
For distance (tools/bake/lod.py): each tower has a core in the colour its faces average to (dark glass, slab edges and
    planting), which the far level shows once the floors' pieces drop; the green walls are at least 4.5 m wide so that they
    stay; the glass sheets, slab edges and planters are each under 32 m long and 4 m in their second side so that the far
    level drops them; the cantilever and the reflector are plain boxes (the reflector's mirror face one sheet) so they keep
    their shape.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS

# ---- the frame: metres east (x) and north (y) of ORIGIN, z metres AHD; shifted into the city's frame at the end
ORIGIN = (151.2003, -33.8840)
# the lot: OSM way 245274989, (lon, lat)
SITE_LL = [(151.2012884, -33.8848217), (151.2012586, -33.8847072), (151.2012302, -33.8846053), (151.2011707, -33.884368),
           (151.2005894, -33.8843918), (151.2001584, -33.8844045), (151.2001667, -33.8846239), (151.200176, -33.8848236),
           (151.2002077, -33.8848459), (151.2005316, -33.8848318), (151.2006959, -33.8848304)]
# ground, m AHD (NSW 5 m elevation model): along Broadway's footpath (y = -36) and the park side (y = -98), by x
GROUND_BROADWAY = [(-20, 15.0), (-5, 15.4), (10, 15.7), (25, 15.9), (40, 16.1), (55, 16.3), (70, 16.5), (85, 16.7), (100, 16.9)]
GROUND_PARK = [(-20, 14.5), (-5, 14.7), (10, 14.9), (25, 15.3), (40, 15.8), (55, 16.3), (70, 16.7), (85, 17.0), (100, 17.3)]
ZB = 13.0                       # everything goes down to here, 1.5 m below the lowest ground the lot touches (the park, west)
# ---- the podium (photographs; its top 16 m over Broadway's middle, 15.8 m AHD)
PODIUM = dict(shop=15.8, first=22.3, band=27.0, top=31.8)    # shop floor, the first floor's soffit, the L3 band, the podium's top
# ---- the towers: plans from the orthophoto's roofs (x, y), corrected for its lean; floors over the podium's top
EAST = [rect(57.0, -55.0, 83.0, -41.0), rect(57.0, -74.5, 86.5, -55.0), rect(60.0, -91.5, 90.0, -74.5)]
EAST_SLOTS = [rect(78.0, -56.3, 90.0, -53.7), rect(81.5, -75.8, 92.0, -73.2), rect(63.0, -95.0, 65.5, -86.5)]  # 2.5 m wide, 5 m deep
WEST = rect(-11.0, -89.0, 28.0, -43.0)
WEST_SLOTS = [rect(13.0, -48.0, 15.5, -40.0)]                # the recess in the north face ("One Central Park 013")
# the slots' dark backs: each slot is open for its outer 1.5 m, dark behind (photographs)
SLOT_BACKS = [rect(78.0, -56.3, 81.5, -53.7), rect(81.5, -75.8, 85.0, -73.2), rect(63.0, -88.0, 65.5, -86.5), rect(13.0, -48.0, 15.5, -44.5)]
F_E, N_E = 3.2, 31              # East tower: floor to floor, floors over the podium (34 storeys with the podium's three)
F_W, N_W = 3.0, 16              # West tower
ROOF_E = PODIUM['top'] + F_E * N_E          # 131.0
ROOF_W = PODIUM['top'] + F_W * N_W          # 79.8
TOP_E = 133.4                   # 117 m over Broadway at the tower (16.4)
# ---- the cantilever (orthophoto, the trusses' published 18 m and 6 m, photographs)
CANT = dict(x0=39.0, x1=57.5, y0=-64.0, y1=-42.0, z0=PODIUM['top'] + F_E * 24, z1=PODIUM['top'] + F_E * 26)   # levels 28-29
REFL = dict(x0=15.0, x1=41.0, y0=-76.0, y1=-54.0, rise=6.0, depth=2.4)   # the reflector frame; 42 m from the facade at x = 57
# ---- heliostats on the West tower's roof (orthophoto): two arrays of two rows of ten
HELIO = [(y, x) for y in (-49.0, -52.8, -82.0, -85.8) for x in np.linspace(-6.0, 25.0, 10)]
# green walls (photographs): (tower, the way its face looks, from and to along the face (x for north and south faces, y
# for east and west ones), z0, z1)
GREEN_WALLS = [('E', 'n', 77.0, 82.0, 35.0, 120.0), ('E', 'n', 67.0, 72.0, 60.0, 98.0), ('E', 'n', 59.0, 64.0, 35.0, 70.0),
               ('E', 'e', -51.0, -46.0, 40.0, 72.0), ('E', 'e', -47.0, -42.0, 72.0, 100.0), ('E', 'e', -70.0, -65.0, 55.0, 90.0),
               ('E', 'e', -64.0, -59.0, 90.0, 118.0), ('E', 'e', -88.0, -83.0, 45.0, 85.0), ('E', 'e', -82.0, -77.0, 85.0, 112.0),
               ('W', 'n', 20.0, 26.0, 22.3, 62.0), ('W', 'n', 2.0, 8.0, 50.0, 79.0), ('W', 'w', -55.0, -46.0, 31.8, 79.0),
               ('W', 'w', -75.0, -67.0, 31.8, 72.0), ('W', 'w', -88.0, -82.0, 40.0, 79.0)]

GLASS_C = '#26313a'             # the towers' glass, dark blue-grey ("One Central Park 006", "Sydney Architecture")
SLAB = '#3c4035'                # slab edges and planter boxes, dark grey with the plants' olive in it
BODY_E = '#4a5446'              # the East tower's core: what its faces average to at a distance (glass, pale balconies, planting)
BODY_W = '#40503a'              # the West tower's core, greener
BALCONY = '#bfbdb5'             # the balconies' pale slabs ("One Central Park, Chippendale, Sydney 01")
BALCONY_W = '#77766f'           # the West tower's balconies, darker grey ("Cantilevered Heliostat")
RAIL = '#8299a0'                # glass balustrades
GREENS = ['#4f6b2f', '#5f7a37', '#3e5829']                   # planter boxes' plants, three tones
WALLS = ['#46652b', '#5d763a', '#3a5530', '#6a7d3c']         # Blanc's green walls
PGLASS = '#2c383e'              # the podium's glass
PODIUM_C = '#2e302e'            # the podium's dark frame and soffits
CLAD = '#c8c7c1'                # the cantilever's pale panels and roof plate ("One Central Park Sydney 001")
STEEL = '#3d4145'               # the open frame, the trusses, the crane
FRAME = '#6b7074'               # the reflector's frame from above: a grid of grey steel over the mirrors' backs (orthophoto)
VOID = '#1d2122'                # the slots' dark backs
MIRRORS = ['#d3dbe1', '#aebfcc', '#e4e7e9', '#9fb0bd']        # the fixed mirrors: sky and sun in them (LIT: the LEDs at night)
HELIO_C = '#b9c5cd'             # the heliostats' mirrors
DECK = '#9a9993'                # roof decks
ROOFPLANT = '#cfcfca'           # roof plant and the maintenance crane's housing
SKYLIGHT = '#6f8f9b'            # the atrium's water-topped skylight
SIGN = '#e0457f'                # Central Park Mall's sign, lit


def xy(lon, lat):
    ox, oy = fwd(*ORIGIN); x, y = fwd(lon, lat); return float(x - ox), float(y - oy)


SITE = Polygon([xy(*p) for p in SITE_LL])


def ground(x, y):
    """Ground (m AHD) at a point, between Broadway and the park."""
    t = np.clip((y + 98) / 62, 0, 1)
    return np.interp(x, *zip(*GROUND_PARK)) * (1 - t) + np.interp(x, *zip(*GROUND_BROADWAY)) * t


class Flat(Wall):
    """A frame lying on the ground: u is x, w is y and d is z, so relief() extrudes a plan (holes and all) between heights."""
    def __init__(s): pass
    def P(s, u, w, d):
        u, w, d = (np.asarray(v, 'f8') for v in np.broadcast_arrays(u, w, d)); return np.stack([u, w, d], -1)


FLAT = Flat()


def slab(m, poly, z0, z1):
    """A plan outline (Polygon or MultiPolygon) extruded from z0 to z1."""
    if not poly.is_empty: FLAT.relief(m, poly, z1, z0)


QUAD = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def obox(m, c, a, b, h):
    """A closed box about centre c with half axes a, b, h (3-vectors), wound outward whatever their handedness."""
    c, a, b, h = (np.asarray(v, 'f8') for v in (c, a, b, h))
    if np.dot(np.cross(a, b), h) < 0: h = -h
    P = [c + i * a + j * b + k * h for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = []
    for q in QUAD:
        n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); mid = sum(P[i] for i in q) / 4
        q = q if np.dot(n, mid - c) > 0 else q[::-1]; f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    m.add(np.array(P), np.array(f))


def abox(m, x0, x1, y0, y1, z0, z1):
    obox(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, 0, 0), (0, (y1 - y0) / 2, 0), (0, 0, (z1 - z0) / 2))


class Face:
    """One straight face of a plan: from a to b with the outside on the right of a walker going a to b (an anticlockwise
    plan's edge seen from outside has a on the left). box(m, u0, u1, d0, d1, z0, z1): u along it, d out of it, z up."""
    def __init__(s, a, b):
        s.a, s.b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); s.L = float(np.linalg.norm(s.b - s.a)); s.U = (s.b - s.a) / s.L
        s.N = np.array([s.U[1], -s.U[0]])
    def box(s, m, u0, u1, d0, d1, z0, z1):
        if u1 - u0 < 1e-3: return
        c = s.a + s.U * (u0 + u1) / 2 + s.N * (d0 + d1) / 2
        obox(m, (c[0], c[1], (z0 + z1) / 2), (*(s.U * (u1 - u0) / 2), 0), (*(s.N * (d1 - d0) / 2), 0), (0, 0, (z1 - z0) / 2))


def faces(poly):
    """The faces of a plan outline, anticlockwise, outside on their right; tiny ones dropped."""
    p = poly.exterior.coords if poly.exterior.is_ccw else list(poly.exterior.coords)[::-1]
    p = list(p); out = []
    for a, b in zip(p, p[1:]):
        if math.dist(a, b) > .4: out.append(Face(a, b))
    return out


def pieces(u0, u1, n):
    """[u0, u1] cut into n equal spans."""
    e = np.linspace(u0, u1, n + 1); return list(zip(e[:-1], e[1:]))


# ------------------------------------------------------------------ the towers
def tower(C, plan, nf, F, body, style, gw, rng, tag):
    """A tower over the podium: its core in the colour it averages to; on every face the glass in sheets under 3.9 m wide and eight
    floors tall, the core showing in their joints; a slab edge each floor; then by face either planter boxes along the edge (with
    hanging plants where `heavy`) or staggered balconies. style(face) gives 'planter', 'heavy' or 'balcony'; gw the face's
    green walls as (u0, u1, z0, z1)."""
    z0 = PODIUM['top']; roof = z0 + nf * F
    slab(C[body], plan.buffer(-.8, join_style=2), z0 - .5, roof)
    for k, fc in enumerate(faces(plan)):
        kind = style(fc); walls = gw(fc)
        if fc.L < 6: continue                                                 # a slot's side: dark, its slabs only seen end on
        ng = max(1, math.ceil(fc.L / 3.9)); cols = pieces(0, fc.L, ng)
        for f0 in range(0, nf, 8):                                            # the glass, in sheets 8 floors tall
            za, zb = z0 + f0 * F, z0 + min(f0 + 8, nf) * F
            for u0, u1 in cols:                                               # the core shows between them: the mullions
                fc.box(C['glass'], u0 + .1, u1 - .1, -.75, -.6, za, zb)
        spans = pieces(0, fc.L, max(1, math.ceil(fc.L / 30)))              # slab edges under 30 m long, so the far level drops them
        for i in range(nf + 1):
            z = z0 + i * F
            for u0, u1 in spans: fc.box(C['slab'], u0, u1, -.8, .45, z - .35, z)
            if i == nf: break
            def walled(u0, u1, za=z, zb=z + F): return any(u0 < w1 and u1 > w0 and za < h1 and zb > h0 for w0, w1, h0, h1 in walls)
            if kind in ('planter', 'heavy'):
                u = rng.uniform(0, 1.5)
                while u < fc.L - .8:
                    L = rng.uniform(3.0, 6.2); u1 = min(u + L, fc.L - .2)
                    if not walled(u, u1):
                        g = C['green'][rng.integers(3)]
                        fc.box(g, u, u1, .05, .8, z, z + .7)                  # the planter's plants, 0.75 by 0.7: gone at the middle level
                        if kind == 'heavy' and rng.random() < .45: fc.box(g, u + .3, u1 - .3, .25, .6, z - 1.5, z - .36)   # trailing under it
                    u = u1 + rng.uniform(.2, 1.2)
            else:                                                             # balconies staggered floor to floor
                u = rng.uniform(0, 2.5)
                while u < fc.L - 2.5:
                    L = rng.uniform(3.0, 6.0); u1 = min(u + L, fc.L - .3)
                    if rng.random() < (.8 if tag == 'E' else .65) and u1 - u > 2.4 and not walled(u, u1):
                        fc.box(C['balcony_w' if tag == 'W' else 'balcony'], u, u1, .4, 2.3, z - .55, z)
                        fc.box(C['rail'], u + .05, u1 - .05, 2.18, 2.28, z, z + .78)       # under 0.8 m, so the middle level drops it
                        if rng.random() < .45: fc.box(C['green'][rng.integers(3)], u + .2, u + min(u1 - u - .4, 2.5), 1.6, 2.15, z, z + .65)
                    u = u1 + rng.uniform(.4, 2.5)
        for i, (w0, w1, h0, h1) in enumerate(walls):                        # Blanc's walls, proud of the slab edges
            fc.box(C['walls'][(k + i) % 4], w0, w1, -.6, .65, max(h0, z0 - 9.5), min(h1, roof))
    return roof


def looks(fc):
    """The way a face looks: n, e, s or w."""
    return 'nesw'[int(((math.degrees(math.atan2(fc.N[0], fc.N[1])) % 360 + 45) % 360) // 90)]


def walls_on(tag, fc):
    """The green walls on a face, as (u0, u1, z0, z1) along it."""
    d = looks(fc); out = []
    if fc.L < 9: return out
    for t, dd, s0, s1, h0, h1 in GREEN_WALLS:
        if t != tag or dd != d: continue
        P = [np.array([s, fc.a[1]]) if d in 'ns' else np.array([fc.a[0], s]) for s in (s0, s1)]
        u0, u1 = sorted(float(np.dot(q - fc.a, fc.U)) for q in P); u0, u1 = max(u0, 0.0), min(u1, fc.L)
        if u1 - u0 > 1: out.append((u0, u1, h0, h1))
    return out


def east_tower(C, rng):
    plan = EAST[0]
    for r in EAST[1:]: plan = plan.union(r)
    for s in EAST_SLOTS: plan = plan.difference(s)
    plan = plan.simplify(.05)
    style = lambda fc: 'balcony' if looks(fc) in 'sw' and fc.L > 9 else 'planter'
    tower(C, plan, N_E, F_E, 'body_e', style, lambda fc: walls_on('E', fc), rng, 'E')
    # the roof: parapet, deck, plant, the maintenance crane
    slab(C['slab'], plan.difference(plan.buffer(-.6)), ROOF_E, ROOF_E + 1.2)
    slab(C['deck'], plan.buffer(-.6), ROOF_E - .1, ROOF_E + .3)
    slab(C['roofplant'], rect(66.0, -84.0, 80.0, -50.0), ROOF_E, TOP_E - .4)
    slab(C['deck'], rect(66.0, -84.0, 80.0, -50.0).buffer(.25, join_style=2), TOP_E - .4, TOP_E)
    slab(C['green'][0], rect(59.0, -89.0, 64.0, -60.0), ROOF_E + .3, ROOF_E + 1.0)              # planting on the roof's west edge
    C['steel'].beam(np.array([79.0, -48.0, TOP_E]), np.array([86.0, -44.0, TOP_E + 2.0]), np.array([0, 0, 1.]), .7, .7)     # crane arm
    return plan


def west_tower(C, rng):
    plan = WEST
    for s in WEST_SLOTS: plan = plan.difference(s)
    style = lambda fc: 'balcony' if looks(fc) == 's' else ('heavy' if looks(fc) in 'nw' else 'planter')
    tower(C, plan, N_W, F_W, 'body_w', style, lambda fc: walls_on('W', fc), rng, 'W')
    # the roof: parapet with planting on its edge, deck, the glazed strip and crane, the heliostats
    slab(C['slab'], plan.difference(plan.buffer(-.6)), ROOF_W, ROOF_W + 1.0)
    slab(C['deck'], plan.buffer(-.6), ROOF_W - .1, ROOF_W + .3)
    slab(C['green'][1], plan.buffer(-.6).difference(plan.buffer(-2.4)), ROOF_W + .3, ROOF_W + 1.0)
    slab(C['skylight'], rect(7.5, -79.0, 13.5, -56.0), ROOF_W + .3, ROOF_W + 1.6)
    slab(C['roofplant'], rect(-4.0, -72.0, 4.0, -63.0), ROOF_W + .3, ROOF_W + 3.2)
    C['steel'].beam(np.array([3.0, -76.0, ROOF_W + 3.2]), np.array([12.0, -58.0, ROOF_W + 4.5]), np.array([0, 0, 1.]), .8, .8)
    t = math.radians(35)
    for y, x in HELIO:                                                     # a post and a square mirror turned to the sun
        abox(C['steel'], x - .15, x + .15, y - .15, y + .15, ROOF_W + .3, ROOF_W + 2.0)
        obox(C['helio'], (x, y, ROOF_W + 2.3), (.92, .92, 0), (-.92 * math.cos(t), .92 * math.cos(t), 1.3 * math.sin(t)), (0, 0, .05))
    return plan


# ------------------------------------------------------------------ the podium
def podium(C, towers):
    """The podium on the whole lot: the shop floor glazed and set back under the first floor, two storeys of glass between a
    dark band and planter rings trailing foliage, its roof between the towers planted, with the atrium's skylight; the
    Central Park Mall sign on Broadway."""
    p = PODIUM; site = SITE.buffer(0)
    slab(C['pglass'], site.buffer(-3.0, join_style=2), ZB, p['first'])                        # shopfronts, set back 3 m
    slab(C['podium'], site.buffer(-3.4, join_style=2), ZB, p['first'] - .05)
    slab(C['podium'], site, p['first'], p['first'] + .9)                                       # the first floor's edge, over the footpath line
    slab(C['pglass'], site.buffer(-.4, join_style=2), p['first'] + .9, p['top'])
    slab(C['podium'], site.buffer(-.2, join_style=2).difference(site.buffer(-.9, join_style=2)), p['band'] - .5, p['band'] + .3)
    for z, w in ((p['first'] + .9, 1.0), (p['band'] + .3, .9), (p['top'], 1.2)):              # planter rings and their plants
        ring = site.buffer(w, join_style=2).difference(site.buffer(-.3, join_style=2))
        slab(C['slab'], ring, z - .2, z + .25); slab(C['green'][0], site.buffer(w - .1, join_style=2).difference(site.buffer(.2, join_style=2)), z + .25, z + .85)
    # the roof between and around the towers
    roof = site.buffer(-.4, join_style=2).difference(towers[0].buffer(.1)).difference(towers[1].buffer(.1))
    slab(C['deck'], roof, p['top'] - .2, p['top'] + .2)
    slab(C['skylight'], rect(33.0, -86.0, 50.0, -70.0), p['top'] + .2, p['top'] + 1.4)
    for x0, x1 in ((31.0, 34.0), (38.0, 41.0), (45.0, 48.0)):                                   # planter strips on the roof garden
        slab(C['green'][1], rect(x0, -66.0, x1, -44.0), p['top'] + .2, p['top'] + 1.1)
    for x, y, r, h in ((36.0, -50.0, 2.2, 5.5), (36.5, -60.0, 2.0, 4.8), (43.0, -55.0, 2.3, 5.0)):   # trees (orthophoto)
        slab(C['green'][2], Point(x, y).buffer(r, 3), p['top'] + 2.0, p['top'] + h)
        abox(C['podium'], x - .2, x + .2, y - .2, y + .2, p['top'] + .2, p['top'] + 2.1)
    # Central Park Mall's sign: a dark panel at the north-west corner with its lit ring ("One Central Park 013")
    fc = Face(xy(151.2005894, -33.8843918), xy(151.2001584, -33.8844045))                 # the lot's Broadway edge, west part
    u = fc.L - 7.0; fc.box(C['podium'], u, u + 4.0, .2, .5, p['first'] + 1.2, p['top'] - .6)
    W = Wall.__new__(Wall); c = fc.a + fc.U * (u + 2.0) + fc.N * .5
    W.O = np.array([c[0], c[1], (p['first'] + p['top']) / 2 + .6]); W.N = np.array([*fc.N, 0.]); W.U = np.array([-W.N[1], W.N[0], 0.])
    W.relief(C['sign'], Point(0, 0).buffer(1.5, 8).difference(Point(0, 0).buffer(1.05, 8)).difference(rect(.6, -.35, 2, .35)), .12, 0)


# ------------------------------------------------------------------ the cantilever and the reflector
def cantilever(C):
    """The truss box at levels 28-29 reaching west from the East tower, clad in pale panels with a band of glass, its top a
    sky garden; the roof plate at the tower's roof over it, carried by an open steel frame at its west end; the reflector:
    a steel frame hung off the box's west end and over the West tower, tilted up to the west, its underside one sheet of
    mirror with the 320 mirrors hung under it at a few angles."""
    c = CANT; z0, z1 = c['z0'], c['z1']
    abox(C['clad'], c['x0'], c['x1'], c['y0'], c['y1'], z0, z0 + 2.4)                             # the bottom chord's cladding
    abox(C['glass'], c['x0'] + .5, c['x1'], c['y0'] + .5, c['y1'] - .5, z0 + 2.4, z1 - 1.8)          # the glazed storey in the trusses
    for y in np.linspace(c['y0'] + .4, c['y1'] - .4, 4):                                             # the four trusses' webs, seen in it
        abox(C['steel'], c['x0'], c['x1'], y - .35, y + .35, z0 + 2.4, z1 - 1.8)
        C['steel'].beam(np.array([c['x0'] + .3, y, z0 + 2.4]), np.array([c['x0'] + 9.0, y, z1 - 1.8]), np.array([0, 1., 0]), .4, .4)
    abox(C['clad'], c['x0'], c['x1'], c['y0'], c['y1'], z1 - 1.8, z1)                               # the top chord's cladding
    slab(C['green'][1], rect(c['x0'] + 1.0, c['y0'] + 1.0, c['x1'] - .5, c['y1'] - 1.0).difference(rect(c['x0'] + 7, c['y0'] + 6, c['x1'] - 3, c['y1'] - 6)), z1, z1 + .9)   # the sky garden
    abox(C['deck'], c['x0'] + 7, c['x1'] - 3, c['y0'] + 6, c['y1'] - 6, z1, z1 + .3)
    # the roof plate and the open frame between it and the box
    abox(C['clad'], c['x0'] - .5, c['x1'], c['y0'] - .5, c['y1'] + .5, ROOF_E - .4, ROOF_E + 1.4)
    for y in (c['y0'] + .4, c['y1'] - .4):
        abox(C['steel'], c['x0'] - .3, c['x0'] + .9, y - .6, y + .6, z1, ROOF_E - .4)              # corner columns
        C['steel'].beam(np.array([c['x0'] + .3, y, z1 + .3]), np.array([c['x0'] + 12.0, y, ROOF_E - .6]), np.array([0, 1., 0]), .5, .5)   # braces
    abox(C['glass'], c['x0'] + 9, c['x1'], c['y0'] + .8, c['y1'] - .8, z1 + .9, ROOF_E - .4)      # the penthouses in the frame, glazed
    for z in np.arange(z1 + F_E, ROOF_E - 1, F_E):                                                # their floors' edges
        abox(C['slab'], c['x0'] + 8.6, c['x1'], c['y0'] + .4, c['y1'] - .4, z - .35, z)
    # the reflector
    r = REFL; L, W = r['x1'] - r['x0'], r['y1'] - r['y0']; t = math.atan2(r['rise'], L)
    e = np.array([math.cos(t), 0, -math.sin(t)]); n = np.array([math.sin(t), 0, math.cos(t)])      # e runs east and down it, n is its up
    cen = np.array([r['x1'] - L / 2 * math.cos(t), (r['y0'] + r['y1']) / 2, z1 + L / 2 * math.sin(t)]) - n * r['depth'] / 2
    ay = np.array([0, W / 2, 0])
    obox(C['frame'], cen, e * L / 2, ay, n * r['depth'] / 2)                                       # the frame
    for i in range(1, 6):                                                                          # its grid of trusses, on top
        obox(C['steel'], cen + e * (i / 6 - .5) * L + n * (r['depth'] / 2 + .25), e * .25, ay, n * .25)
    for j in range(1, 5):
        obox(C['steel'], cen + np.array([0, (j / 5 - .5) * W, 0]) + n * (r['depth'] / 2 + .25), e * L / 2, np.array([0, .25, 0]), n * .25)
    obox(C['mirror'][0], cen - n * (r['depth'] / 2 + .2), e * (L / 2 - .3), ay * (1 - .6 / W), n * .15)   # its mirror face
    for i in range(20):                                                                            # 20 by 16 mirrors under it
        for j in range(16):
            u = (i + .5) / 20 * L - L / 2; v = (j + .5) / 16 * W - W / 2; k = (i * 7 + j * 3) % 4
            tip, roll = math.radians((-14, -6, 4, 12)[k]), math.radians((-18, 10, -6, 16)[(i + 2 * j) % 4])
            a1 = (e * math.cos(tip) - n * math.sin(tip)) * .6; a2 = (np.array([0, math.cos(roll), 0]) - n * math.sin(roll)) * .62
            obox(C['mirror'][k], cen + e * u + np.array([0, v, 0]) - n * (r['depth'] / 2 + .75), a1, a2, n * .05)


def one_central_park():
    p = Paint(); rng = np.random.default_rng(1414)
    C = dict(glass=p(GLASS_C, GLASS), slab=p(SLAB), body_e=p(BODY_E), body_w=p(BODY_W), balcony=p(BALCONY), balcony_w=p(BALCONY_W),
             rail=p(RAIL), green=[p(g) for g in GREENS], walls=[p(g) for g in WALLS], pglass=p(PGLASS, GLASS),
             podium=p(PODIUM_C), clad=p(CLAD), steel=p(STEEL), frame=p(FRAME), void=p(VOID, DARK), mirror=[p(m, LIT) for m in MIRRORS], helio=p(HELIO_C), deck=p(DECK),
             roofplant=p(ROOFPLANT), skylight=p(SKYLIGHT, GLASS), sign=p(SIGN, LIT))
    e = east_tower(C, rng); w = west_tower(C, rng)
    for r in SLOT_BACKS: slab(C['void'], r, PODIUM['top'], ROOF_W if r.bounds[0] < 30 else ROOF_E)
    podium(C, (e, w)); cantilever(C)
    ox, oy = (float(v) for v in fwd(*ORIGIN))
    return [(n, k, V + np.array([ox, oy, 0.]), Fc, *rest) for n, k, V, Fc, *rest in p.models('One Central Park')]
