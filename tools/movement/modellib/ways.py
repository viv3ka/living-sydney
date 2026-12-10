"""Which way a count runs along, from what its source says of the site (the orchestrator's decision of 8 December 2026).

A site used to be matched along its nearest link, which at a corner can be a side street's carriageway, steps or a path
into a plaza running across the street counted: William Street between College and Yurong Streets was set against the
side street. Each source's own words now give the way, and the nearest link only where they say nothing:

- the City of Sydney's surveys and automatic counters ("Harris Street, Between Allen Street and Fig Street", "St James
  Road, North side, between ...", "George Street, Intersection of George Street and Wynyard Street"): the street named first, its bearing where it passes the point (OpenStreetMap's named ways,
  as the bake read them into `.geo/<city>/osm/layers.pkl`); where that street is not mapped by its name within NAME_M,
  the line from the first street it lies between to the second. A side named ("North side") keeps that footpath alone;
- the City of Melbourne's pedestrian counters: the directions they count (`dirs`, east and west or north and south). These
  are nominal, a street's on a grid laid off true and a bridge's or a trail's however it runs (Sandridge Bridge, 43 degrees
  off north, counts "north and south"; the State's Iron Cove Bridge cycleway, 50 degrees off), so they choose only between
  the ways that pass the point, a street and its cross street at a corner: links within NOMINAL_M of its nearest;
- the City of Melbourne's count lines: the street that begins the line's name ("Swanston St, cycle Lane"), along it for a
  road, lane or path, across it for a crossing;
- Casey's counters: the directions in their names ("People Movements North/South");
- the State's counters: the directions they count, else the street that begins the name;
- a junction's count (its arms through a ring) and a bike shed need no way.

A way from a street's bearing holds a link within 25 degrees of it; a compass direction, nominal on a grid laid off true
(Melbourne's centre runs some 20 degrees off), within 40.
"""
import difflib, os, pickle, re

import numpy as np

from . import network as N

TYPES = {'street': 'st', 'st': 'st', 'road': 'rd', 'rd': 'rd', 'avenue': 'ave', 'ave': 'ave', 'av': 'ave', 'parade': 'pde',
         'pde': 'pde', 'highway': 'hwy', 'hwy': 'hwy', 'lane': 'ln', 'ln': 'ln', 'terrace': 'tce', 'tce': 'tce', 'drive': 'dr',
         'dr': 'dr', 'place': 'pl', 'pl': 'pl', 'crescent': 'cres', 'cres': 'cres', 'boulevard': 'bvd', 'bvd': 'bvd',
         'blvd': 'bvd', 'square': 'sq', 'sq': 'sq', 'circuit': 'cct', 'cct': 'cct', 'court': 'ct', 'ct': 'ct', 'grove': 'gr',
         'gr': 'gr', 'esplanade': 'esp', 'esp': 'esp', 'promenade': 'prom', 'prom': 'prom', 'mall': 'mall', 'walk': 'walk',
         'way': 'way', 'trail': 'trail', 'bridge': 'br', 'br': 'br'}
COMPASS = {'north': (0, 1), 'south': (0, 1), 'east': (1, 0), 'west': (1, 0), 'northbound': (0, 1), 'southbound': (0, 1),
           'eastbound': (1, 0), 'westbound': (1, 0), 'north westbound': (-1, 1), 'south eastbound': (-1, 1),
           'north eastbound': (1, 1), 'south westbound': (1, 1)}
SIDE = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
NAME_M = 40.0         # metres: the street a site names must pass this near its point
BETWEEN_M = 300.0     # metres: the streets it lies between, this near
ALONG_COS = 0.9       # a link runs along a street's way within 25 degrees
COMPASS_COS = 0.77    # and along a compass direction within 40
NOMINAL = 'the directions it counts'
NOMINAL_M = 10.0      # metres: a compass direction chooses between the links this much further off than the nearest, no more
SAME = 0.85           # names this alike are one (the sources' slips: Gratton for Grattan, Darlinghust, Downling, Princess)
SURVEYS = ('cos-walking-count-surveys', 'cos-automatic-hourly-pedestrian-counts')
NONE_NEEDED = ('city-of-sydney-bicycle-counts', 'com-super-tuesday-bike-counts', 'tfnsw-bike-shed-usage')
STATE = ('tfnsw-historic-cycle-counters', 'dtp-bicycle-volume-speed')


def split(name):
    """A street's name as (its body, its kind or None): 'St James Road' -> ('st james', 'rd'); 'Swanston' -> ('swanston', None)."""
    w = re.sub(r"[’']", '', str(name).lower()); w = re.sub(r'[^a-z0-9]+', ' ', w).split()
    if not w: return '', None
    if w[0] == 'saint': w[0] = 'st'
    if w[0] == 'little': w[0] = 'lt'
    if len(w) > 1 and w[-1] in TYPES: return ' '.join(w[:-1]), TYPES[w[-1]]
    return ' '.join(w), None


def alike(a, b, strict):
    """How alike two split names are (0 to 1); a kind given on one side and not the other, or two kinds that differ, count
    as unlike where `strict` (the City of Sydney's names always give the kind)."""
    if a[1] != b[1] and (strict or (a[1] and b[1])): return 0.0
    return difflib.SequenceMatcher(None, a[0], b[0]).ratio()


def _vec(v):
    v = np.asarray(v, float); n = np.hypot(*v); return v / n if n else None


def said(site):
    """What a site's source says of its way: {'street', 'strict', 'between', 'side', 'compass', 'across'}, or {} where it says
    nothing the model can use."""
    src, name = site.src, site.name or ''
    if src in NONE_NEEDED: return {}
    if src in SURVEYS:
        # "Harris Street, Between Allen Street and Fig Street"; "George Street, Intersection of George Street and Wynyard
        # Street": each the street it counts first
        m = re.match(r'\s*([^,]+?)\s*,\s*(?:(north|south|east|west) side\s*,\s*)?(?:between\s+(.+?)\s+and\s+(.+?)|intersections? of\s+.+?)?\s*(?:,.*)?$', name, re.I)
        if not m: return {}
        out = {'street': m.group(1), 'strict': True}
        if m.group(2): out['side'] = m.group(2).lower()
        if m.group(3): out['between'] = (m.group(3), m.group(4))
        return out
    if src == 'com-pedestrian-hourly' or src in STATE:
        d = [x.lower().strip() for x in (getattr(site, 'dirs', None) or [])]
        c = next((COMPASS[x] for x in d if x in COMPASS), None)
        if c is not None: return {'compass': c}
        if src in STATE:
            m = re.match(r'\s*([A-Za-z .]+?\b(?:street|st|road|rd|avenue|ave|parade|pde|highway|hwy|lane|ln|drive|dr))\b', name, re.I)
            return {'street': m.group(1), 'strict': False} if m else {}
        return {}
    if src == 'com-transport-activity-counts':
        if getattr(site, 'on', None) not in ('road', 'cycle lane', 'bike lane', 'path', 'crossing'): return {}
        return {'street': name.split(',')[0].strip(), 'strict': False, 'across': site.on == 'crossing'}
    if src == 'casey-pedestrian-hourly':
        m = re.search(r'\b(north/south|east/west)\b', name, re.I)
        return {'compass': (0, 1) if m.group(1).lower().startswith('north') else (1, 0)} if m else {}
    return {}


class Streets:
    """OpenStreetMap's named ways near the counts, as the bake read them: names and lines in the network's metres."""

    def __init__(self, names, lines, source=''):
        import shapely
        self.names = list(names); self.split = [split(n) for n in self.names]
        self.lines = [shapely.LineString(np.asarray(c, float)) for c in lines]
        self.tree = shapely.STRtree(self.lines); self.source = source

    def near(self, p, r):
        import shapely
        pt = shapely.Point(*p)
        return [(int(i), float(self.lines[i].distance(pt))) for i in self.tree.query(pt.buffer(r))]

    def find(self, name, p, r, strict):
        """The way named `name` nearest p within r: (its nearest point, its unit bearing there) or None."""
        import shapely
        want = split(name); best = None
        for i, d in self.near(p, r):
            if d > r: continue
            a = alike(want, self.split[i], strict)
            if a < SAME: continue
            key = (-round(a, 3), d)
            if best is None or key < best[0]: best = (key, i)
        if best is None: return None
        L = self.lines[best[1]]; s = L.project(shapely.Point(*p))
        q = np.array(L.interpolate(s).coords[0]); a = np.array(L.interpolate(max(s - 3, 0)).coords[0]); b = np.array(L.interpolate(min(s + 3, L.length)).coords[0])
        u = _vec(b - a)
        return (q, u) if u is not None else None


def way(site, p, streets):
    """The way site counts along: (unit vector, cosine a link must reach to run along it, what told us, the named street's
    nearest point or None, the side kept as a unit vector or None); (None, None, 'nothing', None, None) where its source
    says nothing the model can use."""
    s = said(site)
    if s.get('compass') is not None:
        c = s['compass']; word = ' and '.join(site.dirs) if getattr(site, 'dirs', None) else ('north and south' if c == (0, 1) else 'east and west')
        return _vec(c), COMPASS_COS, f'{NOMINAL} ({word})', None, None
    if s.get('street') and streets is not None:
        f = streets.find(s['street'], p, NAME_M, s['strict'])
        if f is not None:
            q, u = f
            side = None
            if s.get('side'):
                n = np.array([-u[1], u[0]]); sv = np.array(SIDE[s['side']], float)
                side = n if n @ sv > 0 else -n
            if s.get('across'): return np.array([-u[1], u[0]]), ALONG_COS, f"across the street it names ({s['street']})", q, None
            return u, ALONG_COS, f"the street it names ({s['street']})" + (f", its {s['side']} side" if side is not None else ''), q, side
        if s.get('between'):
            fa = streets.find(s['between'][0], p, BETWEEN_M, True); fb = streets.find(s['between'][1], p, BETWEEN_M, True)
            if fa is not None and fb is not None and np.hypot(*(fb[0] - fa[0])) > 20:
                return _vec(fb[0] - fa[0]), ALONG_COS, f"the two streets it lies between ({s['between'][0]}, {s['between'][1]})", None, None
    return None, None, 'nothing: its nearest link', None, None


def load(city, sites, grid, root=N.ROOT, reach=400.0):
    """The named ways within `reach` of any site, from the bake's `.geo/<city>/osm/layers.pkl`, cached in the model's work
    folder by that file's size and time; None where the bake's layers are not on disk (every site then runs along its
    nearest link, as before)."""
    path = os.path.join(root, '.geo', city, 'osm', 'layers.pkl')
    if not os.path.exists(path): N.log(f'no {path}: each count runs along its nearest link'); return None
    xy = np.array([grid.fwd(s.lon, s.lat) for s in sites], float)
    key = N.digest(os.path.getsize(path), int(os.path.getmtime(path)), xy.round(1).tobytes(), reach, 'ways1')
    cache = os.path.join(N.work_dir(city, root), f'streets-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: names, lines = pickle.load(f)
        return Streets(names, lines, path)
    import shapely
    from scipy.spatial import cKDTree
    with open(path, 'rb') as f: L = pickle.load(f)
    kd = cKDTree(xy); names, lines = [], []
    for r in L['road']:
        g, name, tunnel = r[0], r[6], r[4]
        if not name or tunnel: continue
        c = shapely.get_coordinates(g)
        if len(c) < 2: continue
        b0, b1 = c.min(0) - reach, c.max(0) + reach
        if not kd.query_ball_point((b0 + b1) / 2, np.hypot(*(b1 - b0)) / 2): continue
        names.append(name); lines.append(c.astype(np.float64))
    del L
    with open(cache, 'wb') as f: pickle.dump((names, lines), f)
    N.log(f'{len(names):,} named ways near the counts, from {path}')
    return Streets(names, lines, path)


def section_ways(city, ids, root=N.ROOT):
    """The OpenStreetMap ways the kept sections name (count-sections.json), from the bake's `.geo/<city>/osm/layers.pkl`,
    which holds every way the network is drawn from, named or not, by its id: {way: (line in the network's metres,
    bridge, tunnel)}. A way the extract lacks is left out; {} where the bake's layers are not on disk. Cached in the
    model's work folder by that file's size and time and the ways asked for."""
    ids = sorted({int(w) for w in ids})
    path = os.path.join(root, '.geo', city, 'osm', 'layers.pkl')
    if not ids or not os.path.exists(path): return {}
    key = N.digest(os.path.getsize(path), int(os.path.getmtime(path)), str(ids), 'sections1')
    cache = os.path.join(N.work_dir(city, root), f'section-ways-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: return pickle.load(f)
    import shapely
    with open(path, 'rb') as f: L = pickle.load(f)
    want, out = set(ids), {}
    for r in L['road']:
        w = r[16][0] if isinstance(r[16], tuple) and r[16] else None
        if w in want: out[int(w)] = (shapely.get_coordinates(r[0]).astype(np.float64), bool(r[3]), bool(r[4]))
    del L
    with open(cache, 'wb') as f: pickle.dump(out, f)
    return out

