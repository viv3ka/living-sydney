"""Melbourne's two high river crossings, for the bake: their deck heights and the towers no footprint holds. Luna Park, with the
Scenic Railway round it and its rides, is in melbourne_luna_park.py. The classical landmarks have files of their own: cities/melbourne_shrine.py, melbourne_government_house.py, melbourne_parliament.py and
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


def landmarks():
    from cities.melbourne_luna_park import luna_park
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
