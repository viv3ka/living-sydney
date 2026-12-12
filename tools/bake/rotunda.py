"""Rotundas and bandstands in parks, built from their mapped outline.

OpenStreetMap maps a park's band rotunda as leisure=bandstand, building=rotunda or a building named Rotunda, usually as the
outline of its roof. Overture carries the outline without those tags, so the bake drew each as a solid block. Here each one
becomes an open pavilion: a plinth with steps, a post at every corner, a rail between the posts, a frieze under the eave and
a roof, in one of three kinds seen in Sydney's parks (photographs on Wikimedia Commons, Category:Rotundas in New South Wales):

  iron       Victorian and Federation: sandstone or brick plinth to chest height, slim iron posts, a braced or picketed rail,
             a lace frieze, an octagonal roof in shingles or corrugated iron with a bell-cast eave (Campsie, Goulburn).
  lantern    the same posts on a low slab, a corrugated roof broken by a raised lantern and a spike (Cabarita).
  classical  round columns, an entablature and a shallow ribbed dome, all white, on a high plinth (Balmoral).

A plan of 5 to 12 corners keeps its corners; a round plan (more corners) is classical and gets eight columns; a square or
oblong one gets corner posts, a post midway along a long side and a hipped roof. The kind's colours are chosen by the OSM
id, so a rotunda keeps its colours from bake to bake. Heights are representative: OpenStreetMap gives almost none.

models() returns MODELS entries (cities/__init__.py): painted pieces, one per colour, kind 'Rotunda', which bake.py treats as
a landmark, so the block Overture drew in the same place is hidden.
"""
import math, re
import numpy as np
from cities.sydney_landmarks import Mesh, wind_outward, unit
from cities.painted import Paint

UP = np.array([0., 0., 1.])
# posts, trim (rail tops, frieze, fascia), roof, plinth, plinth cap; and the rail's infill
IRON = [(('#2f5a3c', '#e8dcb0', '#6b6156', '#c8a46e', '#d9bd8a'), 'brace'),     # Campsie: green and cream, shingles, sandstone
        (('#f0ede4', '#f0ede4', '#46604c', '#c8a46e', '#d9bd8a'), 'picket'),    # white iron, green roof
        (('#e9dfc2', '#3f5a3a', '#9a3b2f', '#9c5540', '#b77a62'), 'brace'),     # cream iron, green trim, red roof, brick
        (('#24362c', '#d8cfb4', '#5b6066', '#b9b2a6', '#cdc7bc'), 'picket')]    # dark green, slate, rendered plinth
LANTERN = [(('#8a2b25', '#efe8d4', '#a8392e', '#b9b2a6', '#c9c3b8'), 'picket'), # Cabarita: red posts, cream lace, red iron
           (('#2f5a3c', '#efe8d4', '#4f6b55', '#b9b2a6', '#c9c3b8'), 'picket')]
CLASSICAL = (('#f2f0ea', '#f2f0ea', '#e9e8e3', '#e4e0d6', '#efece4'), 'baluster')


def find(pbf):
    """[(osm id, name, ring of (lon, lat))]: every rotunda and bandstand the extract maps as an area."""
    import osmium
    out = []
    fp = osmium.FileProcessor(pbf).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('leisure', 'building'))
    for o in fp:
        if not o.is_area(): continue
        t = dict(o.tags); nm = t.get('name', '')
        if not (t.get('leisure') == 'bandstand' or t.get('building') == 'rotunda' or ('building' in t and re.search(r'\brotunda\b|\bbandstand\b', nm, re.I))): continue
        if t.get('building') in ('stage',): continue
        for poly in o.outer_rings():
            out.append((o.orig_id(), nm, np.array([(p.lon, p.lat) for p in poly])[:-1])); break
    return out



def plan(ring):
    """(kind, corners, centre) for an outline in metres, or None for one that is no rotunda (a stage, a terrace)."""
    from shapely.geometry import Polygon
    p = Polygon(ring)
    if not p.is_valid: p = p.buffer(0)
    if p.geom_type != 'Polygon' or not 8 <= p.area <= 260: return None
    p = p.simplify(0.15); c = np.array(p.centroid.coords[0]); r = np.asarray(p.exterior.coords)[:-1]
    if not p.exterior.is_ccw: r = r[::-1]
    circ = 4 * math.pi * p.area / p.length ** 2; box_ = p.minimum_rotated_rectangle; fill = p.area / box_.area
    if circ > 0.85 and len(r) > 12: return 'round', r, c
    if circ > 0.85 and len(r) >= 5: return 'poly', r, c
    if fill > 0.9:
        b = np.asarray(box_.exterior.coords)[:-1]; ab = sorted([np.hypot(*(b[1] - b[0])), np.hypot(*(b[2] - b[1]))])
        if ab[1] / ab[0] < 3: return 'square', b if Polygon(b).exterior.is_ccw else b[::-1], c
    return None


def solid(m, lo, hi):
    """A closed solid between two convex rings of 3D points with the same count: walls, a floor and a roof."""
    lo, hi = np.asarray(lo, 'f8'), np.asarray(hi, 'f8'); k = len(lo); a = np.arange(k); j = (a + 1) % k
    v = np.vstack([lo, hi, lo.mean(0), hi.mean(0)])
    m.add(v, np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3),
                             np.column_stack([j, a, np.full(k, 2 * k)]), np.column_stack([k + a, k + j, np.full(k, 2 * k + 1)])]))


def shell(m, rings):
    """A closed roof: bands between successive rings (scaled copies of one plan, bottom first), shut below by a flat ceiling
    and above by a point or a cap."""
    for lo, hi in zip(rings, rings[1:]): m.loft(lo, hi)
    k = len(rings[0]); a = np.arange(k); j = (a + 1) % k; c = rings[0].mean(0)
    m.add(np.vstack([rings[0], c]), np.column_stack([j, a, np.full(k, k)]))
    top = rings[-1]
    if np.ptp(top[:, :2], axis=0).max() > 1e-3: m.add(np.vstack([top, top.mean(0)]), np.column_stack([a, j, np.full(k, k)]))


def post(m, a, z0, z1, w, sides=4):
    """An upright from z0 to z1 at a, w across: square, or round with `sides` sides."""
    t = np.radians(np.arange(sides) * 360 / sides + (45 if sides == 4 else 0)); rr = w / 2 / (math.cos(math.pi / sides) if sides == 4 else 1)
    ring = np.column_stack([a[0] + rr * np.cos(t), a[1] + rr * np.sin(t)])
    solid(m, np.column_stack([ring, np.full(sides, z0)]), np.column_stack([ring, np.full(sides, z1)]))


def bar(m, a, b, w, d):
    """A box from a to b, w high and d deep; upright if a and b stand one above the other."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = unit(b - a)
    m.beam(a, b, UP if abs(e[2]) < 0.9 else np.array([1., 0, 0]), w, d)


def design(osm_id, ring):
    """The choices that make one rotunda, as plain values: what a tool would let someone change. None for an outline that is
    no rotunda. kind: the plan (round, poly, square); style: iron, lantern or classical; colours: posts, trim, roof, plinth,
    plinth cap; infill: brace, picket or baluster; plinth: its height above the highest ground, m; door: the edge of the
    plan the steps come up to; posts: their height, m; rise: the roof's, m. Drawn from the OSM id, so the same each bake."""
    pl = plan(ring)
    if pl is None: return None
    kind, R0, c = pl; rnd = np.random.default_rng(osm_id); rad = float(np.mean(np.hypot(*(R0 - c).T)))
    style = 'classical' if kind == 'round' else 'lantern' if rnd.random() < 0.3 else 'iron'
    colours, infill = CLASSICAL if style == 'classical' else (LANTERN if style == 'lantern' else IRON)[int(rnd.integers(0, 4 if style == 'iron' else 2))]
    ph = {'classical': 1.2, 'lantern': 0.25}.get(style, 0.8 + 0.3 * rnd.random())
    n_edge = 16 if kind == 'round' else len(R0)
    return dict(kind=kind, style=style, colours=list(colours), infill=infill, plinth=round(ph, 2), door=int(rnd.integers(0, n_edge)),
                posts=round((2.9 if style == 'classical' else 2.7) + 0.06 * rad, 2), radius=round(rad, 2),
                rise=round(0.42 * rad if style == 'classical' else (0.62 if kind != 'square' else 0.5) * rad + 0.5, 2))


def models(osm_id, name, ring, z0, zt, d=None):
    """MODELS entries for one rotunda: `ring` its outline in local metres, z0 and zt the lowest and highest ground under it,
    d its design (design() when not given)."""
    d = d or design(osm_id, ring)
    if d is None: return []
    kind, R0, c = plan(ring); rad = d['radius']; style = d['style']
    if kind == 'round':
        t = np.radians(np.arange(16) * 22.5); ring16 = c + rad * np.column_stack([np.cos(t), np.sin(t)])
        roof_plan, posts_at = ring16, c + rad * 0.84 * np.column_stack([np.cos(t[::2]), np.sin(t[::2])])
    else:
        roof_plan = R0
        posts_at = [c + (q - c) * 0.86 for q in R0]
        if kind == 'square':
            for q0, q1 in zip(R0, np.roll(R0, -1, axis=0)):
                if np.hypot(*(q1 - q0)) > 4.2: posts_at.append(c + ((q0 + q1) / 2 - c) * 0.86)
        posts_at = np.array(posts_at)
    (cp, ct, cr, cs, cc), infill = d['colours'], d['infill']
    P = Paint(); at = lambda q, s: c + (q - c) * s
    k3 = lambda pts, z: np.column_stack([pts, np.full(len(pts), z)])
    # ---- the plinth, its cap and the steps
    ph = d['plinth']; zf = zt + ph
    solid(P(cs), k3(at(roof_plan, 0.9), z0 - 0.6), k3(at(roof_plan, 0.9), zf - 0.08)); solid(P(cc), k3(at(roof_plan, 0.93), zf - 0.08), k3(at(roof_plan, 0.93), zf))
    n_edge = len(roof_plan); door = d['door'] % n_edge; q0, q1 = at(roof_plan[door], 0.9), at(roof_plan[(door + 1) % n_edge], 0.9)
    mid = (q0 + q1) / 2; out = unit(np.append(mid - c, 0))[:2]; along = unit(np.append(q1 - q0, 0))[:2]
    steps = int(round((zf - z0) / 0.17)) if ph > 0.4 else 0; sw = min(np.hypot(*(q1 - q0)) * 0.8, 2.2)
    for s in range(1, steps + 1):
        top = z0 + (zf - z0) * s / (steps + 1) if s < steps + 1 else zf; reach = (steps + 1 - s) * 0.3
        bar(P(cs), np.append(mid, (top + z0 - 0.4) / 2), np.append(mid + out * reach, (top + z0 - 0.4) / 2), top - z0 + 0.4, sw)
    # ---- posts and the rail between them, open where the steps come up
    H = d['posts']; zc = zf + H
    pw = 0.36 if style == 'classical' else 0.15
    for q in posts_at:
        post(P(cp), q, zf, zc, pw, 8 if style == 'classical' else 4)
        if style != 'classical': post(P(ct), q, zf, zf + 0.35, pw + 0.08)       # a moulded foot
    ang = np.arctan2(*(posts_at - c).T[::-1]); order = np.argsort(ang); posts_at = posts_at[order]
    door_dir = math.atan2(out[1], out[0])
    for a, b in zip(posts_at, np.roll(posts_at, -1, axis=0)):
        m2 = (a + b) / 2; dm = math.atan2(*(m2 - c)[::-1])
        if abs((dm - door_dir + math.pi) % (2 * math.pi) - math.pi) < math.pi / max(len(posts_at), 4): continue
        L = np.hypot(*(b - a)); e = (b - a) / L; a1, b1 = a + e * pw / 2, b - e * pw / 2
        bar(P(ct), np.append(a1, zf + 0.95), np.append(b1, zf + 0.95), 0.08, 0.1); bar(P(cp), np.append(a1, zf + 0.12), np.append(b1, zf + 0.12), 0.06, 0.06)
        if infill == 'brace':
            bar(P(ct), np.append(a1, zf + 0.15), np.append(b1, zf + 0.9), 0.07, 0.04); bar(P(ct), np.append(a1, zf + 0.9), np.append(b1, zf + 0.15), 0.07, 0.04)
        else:
            w_ = 0.09 if infill == 'baluster' else 0.04; step = 0.24 if infill == 'baluster' else 0.13; n = max(1, int((L - pw) / step))
            for i in range(1, n): q = a1 + (b1 - a1) * i / n; post(P(ct if infill == 'picket' else cp), q, zf + 0.15, zf + 0.92, w_, 4)
        if style != 'classical':      # the lace frieze under the eave, and a bracket at each post
            bar(P(ct), np.append(a1, zc - 0.25), np.append(b1, zc - 0.25), 0.4, 0.03)
            for q, s in ((a, 1), (b, -1)): bar(P(ct), np.append(q + e * s * pw / 2, zc - 0.75), np.append(q + e * s * 0.55, zc - 0.45), 0.05, 0.04)
    # ---- the eave and the roof
    eh = 0.55 if style == 'classical' else 0.22                       # an entablature or a fascia
    solid(P(ct), k3(at(roof_plan, 0.92 if style == 'classical' else 1.0), zc), k3(at(roof_plan, 0.92 if style == 'classical' else 1.0), zc + eh))
    zr = zc + eh
    if style == 'classical':
        solid(P(ct), k3(at(roof_plan, 0.97), zr), k3(at(roof_plan, 0.97), zr + 0.18)); zr += 0.18
        rise = d['rise']; tt = np.linspace(0, math.pi / 2, 7)[:-1]
        rings = [k3(at(roof_plan, 0.9 * math.cos(x)), zr + rise * math.sin(x)) for x in tt]
        shell(P(cr), rings + [k3(at(roof_plan, 0.12), zr + rise * 0.99)])
        top = zr + rise; post(P(ct), c, top - 0.1, top + 0.5, 0.5, 8); post(P(ct), c, top + 0.5, top + 0.62, 0.7, 8); post(P(ct), c, top + 0.62, top + 1.1, 0.18, 8)
    else:
        rise = d['rise']
        if style == 'lantern':
            lo = [k3(at(roof_plan, 1.04), zr), k3(at(roof_plan, 0.86), zr + 0.18 * rise), k3(at(roof_plan, 0.42), zr + 0.6 * rise)]
            shell(P(cr), lo)
            zl = zr + 0.6 * rise; solid(P('#6d4a33'), k3(at(roof_plan, 0.36), zl - 0.05), k3(at(roof_plan, 0.36), zl + 0.55))   # the louvred lantern
            shell(P(cr), [k3(at(roof_plan, 0.5), zl + 0.55), k3(at(roof_plan, 0.4), zl + 0.62), k3(at(roof_plan, 0.0), zl + 0.55 + 0.35 * rise)])
            top = zl + 0.55 + 0.35 * rise
        else:
            prof = [(1.05, 0), (0.88, 0.1), (0.62, 0.38), (0.32, 0.7), (0.0, 1.0)] if kind != 'square' else [(1.05, 0), (0.86, 0.12), (0.0, 1.0)]
            if kind == 'square':      # hipped: the ridge runs along the long side
                rings = [k3(at(roof_plan, s), zr + f * rise) for s, f in prof[:2]]
                d0, d1 = roof_plan[1] - roof_plan[0], roof_plan[2] - roof_plan[1]; lng = d0 if np.hypot(*d0) >= np.hypot(*d1) else d1
                hl = max(0.0, (max(np.hypot(*d0), np.hypot(*d1)) - min(np.hypot(*d0), np.hypot(*d1))) / 2) * 0.86
                e = unit(np.append(lng, 0))[:2]; rp = np.array([c + e * hl * np.sign(np.dot(q - c, e)) for q in roof_plan])
                rings.append(k3(rp, zr + rise)); shell(P(cr), rings)
            else:
                shell(P(cr), [k3(at(roof_plan, s), zr + f * rise) for s, f in prof])
            top = zr + rise
        post(P(cp), c, top - 0.2, top + 0.9, 0.07, 4); post(P(cp), c, top + 0.35, top + 0.55, 0.2, 6)   # the finial and its ball
    nm = name or 'Rotunda'
    out_ = []
    for (col, tint), m in P.m.items():
        v, f = m.arrays(); out_.append((nm, 'Rotunda', v, wind_outward(v, f), 'structure', tint, col))
    return out_
