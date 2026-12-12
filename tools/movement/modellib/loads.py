"""Each component's load on every link (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2): its origins and destinations
from G's arrays and S's stops, laid on the network by assign.run, cached in .geo/<city>/movement/model/loads/ under a hash of
everything the load depends on (the network's version, the component, the trip ends' files), so that changing a scale costs
nothing and a rerun after a rebake or a new TableBuilder table recomputes only what changed.

A load is float32 (links, 2, columns): people a day along each link's own direction and against it, for the component's
own mass (people for stops, the survey's or the Census's trips for components held to the survey, jobs or places for the
others, whose scale the fit finds). A cells or pairs component has one column. A stops component has two for each band of
the day: alightings, laid from the stop to the homes and jobs round it, and boardings, laid the same way, whose direction
the week turns round.
"""
import hashlib, json, os, time
import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree

from . import network as N, assign as A, components as Cm, doors as Dr, malls as Ml, water as Wt, platforms as Pf
from .trips import BAND_KEYS, BANDS, Ends, Stops

ATTACH = {100: dict(k=6, reach=150.0, far=600.0), 200: dict(k=8, reach=200.0, far=800.0), 500: dict(k=8, reach=350.0, far=1500.0)}
MARGIN_SPEED = {'walk': 0.8, 'ride': 0.6}   # the least cost a metre assumed when cutting a block's part of the network

# The draws (the orchestrator's decision on the review of b24c1c4, 9 December 2026): a link's figure is the mean of k draws of
# each origin's routes (assign.run), k by the component's draw group, one where none is named. The walks to and from stops
# and from the places visitors go leave from few origins, each sending thousands, so that all of a station's walkers
# followed one draw; the walks about a centre are the mean of k draws, each balanced on its own. The k's were chosen by
# laying each component at one to 64 draws on two seeds, in both cities, and taking the cheapest set that holds nine in ten
# of the estimated walking links of 1,000 or more a weekday within x1.13 of the other seed (docs/active-travel/
# handoff-model.md, "The draw"); more draws of a bus stop's or a visitors' place's walks bought nearly nothing.
SEED = 1
DRAWS = {'walk.rail': 64, 'walk.tram': 32, 'walk.bus': 4, 'walk.visitors': 16, 'walk.centre': 8}


def draw_group(comp):
    """The group a component's draws are keyed to: the walks about a centre's two parts one, so that with one balance they
    sum to the whole whatever the knots; every other component its own, so that errands, school and work from one home take
    their own detours."""
    return 'walk.centre' if getattr(comp, 'part', None) else comp.key


def draws(inp, comp):
    """What a component is drawn by, in every cache key that rests on it: the seed, the scheme, how a point joins the
    network (A.JOINS), its k (inp.k, else DRAWS, by its group) and, for a walk with the joins rule on (`ends_at_doors`),
    where its ends join (doors.py)."""
    k = getattr(inp, 'k', None); k = DRAWS if k is None else k
    rec = {'seed': int(getattr(inp, 'seed', SEED)), 'scheme': A.SCHEME, 'joins': A.JOINS, 'k': int(k.get(draw_group(comp), 1))}
    if getattr(inp, 'ends_at_doors', False) and getattr(comp, 'mode', None) == 'walk': rec['ends'] = inp.joins_rule()      # doors.py
    return rec


def join_ends(inp, G, xy, res):
    """The nodes a component's trip ends join the network at (cells, or blocks of them, of res metres): with the joins
    rule on (`ends_at_doors`), a walk's where people come out (doors.py); else, and a ride's, at the nearest nodes."""
    if G.mode == 'walk' and getattr(inp, 'ends_at_doors', False): return Dr.join(G, xy, inp.doors(), **ATTACH[res])
    return G.attach(xy, **ATTACH[res])


def councils(city, ends, root=N.ROOT):
    """The council area (ABS 2021 LGA code, as a string; '' outside every one) of each 100 m cell's centre, cached."""
    path = os.path.join(N.work_dir(city, root), 'councils.npz')
    if os.path.exists(path):
        z = np.load(path, allow_pickle=True); return z['codes'], z['idx'], z['names']
    import shapely, sys
    sys.path.insert(0, os.path.join(root, 'tools', 'movement'))
    from endslib.census import read_shapes, to_local
    ste = '2' if city == 'melbourne' else '1'
    zp = os.path.join(root, '.geo', 'dl', 'ends', 'LGA_2021_AUST_GDA2020_SHP.zip')
    a, geoms = read_shapes(zp, 'LGA_2021_AUST_GDA2020.shp', f"STE_CODE21 = '{ste}'", ['LGA_CODE21', 'LGA_NAME21'])
    geoms = to_local(ends.grid, geoms)
    X, Y = ends.centres()
    ok = ~shapely.is_missing(geoms)
    tree = shapely.STRtree(np.where(ok, geoms, shapely.Point(1e9, 1e9)))
    pi, gi = tree.query(shapely.points(X.ravel(), Y.ravel()), predicate='within')
    idx = np.full(X.size, -1); idx[pi] = gi; idx = idx.reshape(X.shape)
    codes = np.array([str(c) for c in a['LGA_CODE21']]); names = np.array([str(c) for c in a['LGA_NAME21']])
    np.savez(path, codes=codes, idx=idx, names=names)
    return codes, idx, names


def _aggregate(mass, X, Y, res):
    """Masses (h, w) summed into blocks of res metres, each placed at its mass's centre. Returns (xy, mass) of the blocks with
    any mass, and each block's cells (for the council rates)."""
    k = res // 100
    if k == 1:
        nz = mass > 0; return np.column_stack([X[nz], Y[nz]]), mass[nz]
    h, w = mass.shape; H, Wd = -(-h // k), -(-w // k)
    pad = lambda a: np.pad(a, ((0, H * k - h), (0, Wd * k - w)))
    m = pad(mass).reshape(H, k, Wd, k).sum((1, 3))
    mx = pad(mass * X).reshape(H, k, Wd, k).sum((1, 3)); my = pad(mass * Y).reshape(H, k, Wd, k).sum((1, 3))
    nz = m > 0
    return np.column_stack([mx[nz] / m[nz], my[nz] / m[nz]]), m[nz]


class Inputs:
    """What every component of a city draws on: the network and its graphs, G's arrays, S's stops, the councils' rates.
    `ends_at_doors`: the joins rule (doors.py), off unless asked for (the joins round follows the mends' bake)."""
    ends_at_doors = False

    def __init__(self, city, box=None, inner=None, root=N.ROOT, city_path=None, procs=8, seed=SEED, k=None, ends_at_doors=False):
        self.city, self.box, self.root, self.procs = city, box, root, procs
        self.ends_at_doors = bool(ends_at_doors)
        self.seed, self.k = int(seed), dict(DRAWS if k is None else k)          # the draws (draws, assign.run)
        self.net = N.load(city, box=box, root=root, city_path=city_path, procs=procs)
        self.net_path = city_path or N.city_dir(city, root)
        self.ends = Ends(city, root); self.stops = Stops(self.ends)
        X, Y = self.ends.centres(); self.X, self.Y = X, Y
        # origins only inside `inner` (east0, north0, east1, north1 in metres; a box run), destinations inside the network's box
        if inner is not None: self.inner = (X >= inner[0]) & (X <= inner[2]) & (Y >= inner[1]) & (Y <= inner[3])
        else: self.inner = np.ones_like(X, bool)
        if box is not None:
            self.outer = (X >= box[0] * 1000) & (X <= box[2] * 1000 + 1000) & (Y >= box[1] * 1000) & (Y <= box[3] * 1000 + 1000)
        else: self.outer = np.ones_like(X, bool)
        self.inner_xy = inner
        self.codes, self.cidx, self.cnames = councils(city, self.ends, root)
        self.graphs = {}

    def graph(self, mode):
        if mode not in self.graphs:
            self.graphs[mode] = A.Graph(self.net, mode, 'tobler')
            if mode == 'walk' and self.ends_at_doors: self.graphs[mode].water = self.water()      # the far step's (water.py)
        return self.graphs[mode]

    def water(self):
        """The map's water, which a walk's far step may not cross (water.py), read once."""
        if not hasattr(self, '_water'): self._water = Wt.read(self.city, self.root)
        return self._water

    def doors(self):
        """The city's large buildings and their doors (doors.py), read once."""
        if not hasattr(self, '_doors'): self._doors = Dr.read(self.city, self.root)
        return self._doors

    def joins_rule(self):
        """Where a walk's ends join, for the caches and the report: the rule, the doors it read and the water its far step
        may not cross."""
        return f'{Dr.RULE} {self.doors().key()} {self.water().key()}'

    def rate_grid(self, mode):
        """Trips a person a weekday by the mode in each cell's council (the survey's), and the basis of each council's."""
        rates, default = Cm.survey_rates(self.city, mode, self.root)
        per = np.array([rates.get(c, (default[0],))[0] for c in self.codes] + [default[0]])
        return per[np.where(self.cidx >= 0, self.cidx, len(self.codes))], rates, default

    def dest(self, comp):
        """A component's destination weight in each cell, from G's arrays (the paths walked for their own sake are points of
        their own: `leisure`)."""
        D = np.zeros_like(self.X)
        for name, w in comp.dest:
            if name == 'centre_draw': D += w * self.centre_draw()
            elif name != 'paths': D += w * self.ends.a(name)
        return np.where(self.outer, D, 0)

    def drives(self):
        """The riding links on a drive through a parkland (leisure.drives), which put a riding count in a park."""
        if not hasattr(self, '_drives'):
            from . import leisure as Le
            self._drives = Le.drives(self.net, self.city, self.root)
        return self._drives

    def leisure(self):
        """The paths walked for their own sake (leisure.py): (mask over links, each rule's mask, the points' xy, their metres
        of path, the paths' nodes)."""
        if not hasattr(self, '_leisure'):
            from . import leisure as Le
            P, parts = Le.paths(self.net, self.city, self.root); xy, m, nodes = Le.points(self.net, P)
            if self.box is not None:
                ins = (xy[:, 0] >= self.box[0] * 1000) & (xy[:, 0] <= self.box[2] * 1000 + 1000) & (xy[:, 1] >= self.box[1] * 1000) & (xy[:, 1] <= self.box[3] * 1000 + 1000)
                xy, m = xy[ins], m[ins]
            self._leisure = (P, parts, xy, m, nodes)
        return self._leisure

    def origin_mass(self, comp):
        if comp.origin == 'survey':
            V = Cm.vista(self.root)
            share = Cm.purpose_share(V, comp.mode, (Cm.WALK_PURPOSES if comp.mode == 'walk' else Cm.RIDE_PURPOSES)[comp.key], less_work=True)
            per, _, _ = self.rate_grid(comp.mode)
            m = self.ends.a('residents') * per * share
        elif comp.origin == 'from_work': m = self.ends.a('jobs') * Cm.from_work_rate(self.city, self.root)[0]
        elif comp.origin == 'visitors': m = self.visitor_mass()
        elif comp.origin == 'centre': m = self.centre_mass()
        elif comp.origin == 'amenity': m = self.ends.a('shops') + self.ends.a('food')
        elif comp.origin in ('walk_home', 'ride_home'): m = 2.0 * self.ends.a(comp.origin)     # there and back
        else: m = self.ends.a(comp.origin)
        return np.where(self.inner, m, 0)

    def shop_visits(self):
        """Visits a weekday a shop or a place to eat takes (the walks about a centre): the survey's trips to shop a person a
        weekday times the box's residents, over the box's shops and places to eat. Returns (visits a place, what it rests on)."""
        if not hasattr(self, '_shop_visits'):
            r, basis = Cm.shop_visits(self.city, self.root)
            res = float(self.ends.a('residents').sum()); places = float((self.ends.a('shops') + self.ends.a('food')).sum())
            v = r * res / max(places, 1.0)
            self._shop_visits = (v, f"{basis}, times the box's {res:,.0f} residents, over its {places:,.0f} shops and places to eat "
                                    f"(Overture): {v:.1f} visits a place a weekday")
        return self._shop_visits

    def eat_places(self):
        """Places to eat counted by their size where the registry holds it: in the City of Melbourne its cafes' and restaurants'
        seats and its bars' patrons (CLUE), over the seats a place to eat has there on average (the seats and patrons of the
        cells that have any, over Overture's places to eat in the same cells); elsewhere one each. Returns (places, what)."""
        if not hasattr(self, '_eat'):
            food = self.ends.a('food')
            if self.ends.has('food_seats'):
                sp = self.ends.a('food_seats') + self.ends.a('bar_patrons'); k = sp > 0
                per = float(sp[k].sum()) / max(float(food[k].sum()), 1.0)
                self._eat = (np.where(k, sp / per, food), f"in the City of Melbourne by their seats and bar patrons (CLUE), {per:.1f} a place; elsewhere one each")
            else: self._eat = (food, 'one each')
        return self._eat

    def centre_mass(self):
        """People present a weekday in each cell, each the origin of one walk about a centre at scale one, which begins at the
        cell's joins: its jobs (Census), the people the stops set down whose walks from the stop end there (set_down), and the
        visits its shops and places to eat take."""
        return self.ends.a('jobs') + self.set_down() + self.shop_visits()[0] * (self.ends.a('shops') + self.ends.a('food'))

    def set_down(self):
        """The people the stops set down a weekday (S's alightings), each present in the cell where the walk from the stop
        ends (the orchestrator's round sixteen, item 1, 10 December 2026): a stop's in the shares its walks from the stop are
        laid in, by its class's component and decay (`stop_walks`, {class: (component, decay)}, which model.run sets from the
        calibrations: walks_from_stops). Under round fifteen's mend 1 they began their walks about a centre at the stop's
        joins, and Flinders Street's left by its doors twice, on the walk from the train and again (70% more at its doors)."""
        walks = getattr(self, 'stop_walks', None)
        if walks is None: raise SystemExit("the people the stops set down are present where their walks from the stop end, by the stops' decays: model.run sets them (Inputs.stop_walks)")
        tag = tuple(sorted((k, c.key, float(b)) for k, (c, b) in walks.items()))
        if getattr(self, '_set_down', (None,))[0] != tag: self._set_down = (tag, walks_from_stops(self))
        return self._set_down[1]

    def centre_draw(self):
        """Each cell's size as a place to go, in visits a weekday: its shops and places to eat at the visits a place takes (a
        place to eat by its seats where the registry counts them: eat_places). A place visitors go is not in it: walk.visitors
        lays each visit, and a visit is laid once (the orchestrator's decision on the review of e749ea1, 8 December 2026)."""
        v = self.shop_visits()[0]
        return v * (self.ends.a('shops') + self.eat_places()[0])

    def visitor_mass(self):
        """Walks a weekday from the places visitors go in each cell: each place's visitors a year over 365, times the walks a
        visit (components.VISITOR_WALKS: to it and away from it)."""
        P = Cm.visitor_places(self.city, self.root)
        m = np.zeros((self.ends.h, self.ends.w))
        if not P: return m
        x, n = self.ends.grid.fwd(np.array([p[0] for p in P]), np.array([p[1] for p in P]))
        c = np.floor((x - self.ends.x0) / self.ends.cell).astype(int); r = np.floor((n - self.ends.n0) / self.ends.cell).astype(int)
        ok = (c >= 0) & (c < self.ends.w) & (r >= 0) & (r < self.ends.h)
        np.add.at(m, (r[ok], c[ok]), np.array([p[2] for p in P])[ok] / 365.0 * Cm.VISITOR_WALKS)
        return m

    def profiles(self):
        """Each class of stop's alightings and boardings by day and hour, summed over its stops inside the run: the shape
        of a stops component's hours within a band."""
        S = self.stops
        r = np.clip(((S.xy[:, 1] - self.ends.n0) // 100).astype(int), 0, self.ends.h - 1); c = np.clip(((S.xy[:, 0] - self.ends.x0) // 100).astype(int), 0, self.ends.w - 1)
        ins = self.inner[r, c]
        return {cls: {'alight': S.alight[ins & (S.cls == cls)].sum(0), 'board': S.board[ins & (S.cls == cls)].sum(0)} for cls in ('rail', 'tram', 'bus')}

    def present_within(self):
        """The people present a weekday within CENTRE_REACH_M of each cell (centre_mass summed over the disc of cells whose
        middles lie within it): how far the counts' scale for the walks about a centre reaches (decision 10)."""
        if not hasattr(self, '_present'):
            from scipy import ndimage
            r = int(round(CENTRE_REACH_M / self.ends.cell)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
            self._present = ndimage.convolve(np.asarray(self.centre_mass(), np.float64), (yy ** 2 + xx ** 2 <= r * r).astype(np.float64), mode='constant')
        return self._present

    def centre_share(self, xy, part):
        """The share of each point's walks about a centre laid at the fitted scale (part 'fit') or at one ('one'), by the
        orchestrator's decision 10 of 8 December 2026: all at the fitted scale where the people present within 800 m are at
        or above the lower quartile of the fit's places' (`centre_knots`, a log-normal's, set by model.run from the sites
        before any load), all at one where they are at or below the least of them, and between the two in a straight line
        against the logarithm of the people present."""
        K = getattr(self, 'centre_knots', None)
        if not K: raise SystemExit('the walks about a centre are laid in two parts by the knots read from the fit\'s sites: model.run sets them')
        lo, hi = float(K['least']), float(K['quartile'])
        if not hi > lo > 0:     # the line between the knots needs the quartile above the least (the review of round twelve)
            raise SystemExit(f"the walks about a centre's knots: the quartile ({hi:,.1f}) must lie above the least ({lo:,.1f}), and the least above nought")
        rho = np.maximum(at_cells(self.present_within(), xy, self.ends, 0.0), 1e-9)
        f = np.clip((np.log(rho) - np.log(lo)) / (np.log(hi) - np.log(lo)), 0.0, 1.0)
        return f if part == 'fit' else 1.0 - f

    def mall_cells(self):
        """The shopping centre each cell lies in (-1 where none) and the centres' names (malls.cells): the walks between two
        places of one centre are made inside it."""
        if not hasattr(self, '_malls'): self._malls = Ml.cells(self.city, self.ends, self.root)
        return self._malls

    def stamp(self):
        return [self.net.version, self.box, self.inner_xy, self.ends.stamp()]


CENTRE_REACH_M = 800       # the people present within this distance of a cell: the walks about a centre's reach


def at_cells(grid, xy, ends, fill):
    """A grid's value at each point by the cell it lies in, `fill` outside the grid."""
    r = np.floor((xy[:, 1] - ends.n0) / ends.cell).astype(int); c = np.floor((xy[:, 0] - ends.x0) / ends.cell).astype(int)
    inside = (r >= 0) & (r < ends.h) & (c >= 0) & (c < ends.w)
    return np.where(inside, grid[np.clip(r, 0, ends.h - 1), np.clip(c, 0, ends.w - 1)], fill)


def _pairs(inp, comp, O_xy, D_xy):
    o, d, flow, unit, standing, info = inp.ends.journeys(comp.mode)
    uw = inp.ends.w * inp.ends.cell // unit; uh = inp.ends.h * inp.ends.cell // unit
    P = coo_matrix((flow, (o, d)), shape=(uw * uh, uw * uh)).tocsr()

    def unit_of(xy):
        c = np.floor((xy[:, 0] - inp.ends.x0) / unit).astype(np.int64); r = np.floor((xy[:, 1] - inp.ends.n0) / unit).astype(np.int64)
        ok = (c >= 0) & (c < uw) & (r >= 0) & (r < uh); return np.where(ok, r * uw + c, -1)
    return (P, unit_of(O_xy), unit_of(D_xy)), {'standing': standing, 'source': info.get('source'), 'unit': unit}


def calibrate_stops(inp, comp, target, what, sample=400, seed=3):
    """The decay (per km) that gives a stops component's walks the target length: the median (what='median') or the mean,
    in metres, of the walks from a sample of its stops, found by a few runs."""
    G = inp.graph('walk'); S = inp.stops
    sel = np.nonzero((S.cls == comp.cls) & (S.day('alight') + S.day('board') > 0))[0]
    inb = inp.inner[np.clip(((S.xy[sel, 1] - inp.ends.n0) // 100).astype(int), 0, inp.ends.h - 1), np.clip(((S.xy[sel, 0] - inp.ends.x0) // 100).astype(int), 0, inp.ends.w - 1)]
    sel = sel[inb]
    if len(sel) > sample: sel = np.random.default_rng(seed).choice(sel, sample, replace=False)
    O_xy = S.xy[sel]; O = (S.day('alight') + S.day('board'))[sel][:, None]
    O_att = _stop_attach(inp, comp, sel)
    Dg = inp.dest(comp); nz = Dg > 0; D_xy = np.column_stack([inp.X[nz], inp.Y[nz]]); D = Dg[nz][:, None]
    D_att = join_ends(inp, G, D_xy, 100)
    mids = (A.BINS[:-1] + A.BINS[1:]) / 2

    def length(beta):          # one draw a stop, the first of the component's
        _, st = A.run(G, O_xy, O_att, O, D_xy, D_att, D, [dict(o=0, d=0, beta=beta, reach=comp.reach)], block=1500, batch=16, procs=inp.procs,
                      seed=draws(inp, comp)['seed'], group=draw_group(comp))
        h = st['hist'][0]
        if what == 'median': c = np.cumsum(h) / h.sum(); return float(np.interp(0.5, c, A.BINS[1:]))
        return float((h * mids).sum() / h.sum())
    lo, hi = 0.2, 8.0; b = 2.0; tries = []
    for _ in range(9):
        L = length(b); tries.append((round(b, 3), round(L)))
        if abs(L - target) < 0.02 * target: break
        if L > target: lo = b
        else: hi = b
        b = (lo * hi) ** 0.5
    N.log(f'{comp.key}: decay {b:.3f}/km gives a {what} walk of {L:.0f} m against {target} m (tries {tries})')
    return b, tries


def calibrate_cells(inp, comp, target, sample=500, seed=5):
    """The decay (per km) that gives a cells component's trips the survey's mean length (metres, along the network), from a
    sample of its origins weighted by their trips, found by a few runs as for the stops. The fault of 8 December 2026: a
    decay taken as one over the survey's mean trip length gives that mean only where destinations lie evenly round every
    origin; where shops cluster in strips and parks lie far apart, the gravity model's trips came out 75% longer than the
    survey's, and the held components laid 3.0 million km on Melbourne's streets a weekday where VISTA's walkers walk 1.7."""
    G = inp.graph(comp.mode)
    m = inp.origin_mass(comp)
    O_xy, O = _aggregate(m, inp.X, inp.Y, comp.res)
    rng = np.random.default_rng(seed)
    if len(O) > sample:
        pick = rng.choice(len(O), sample, replace=False, p=O / O.sum()); O_xy, O = O_xy[pick], np.ones(sample)
    O = O[:, None]; O_att = join_ends(inp, G, O_xy, comp.res)
    Dg = inp.dest(comp); nz = Dg > 0; D_xy = np.column_stack([inp.X[nz], inp.Y[nz]]); D = Dg[nz][:, None]
    D_att = join_ends(inp, G, D_xy, 100)

    def length(beta):          # one draw an origin, the first of the component's
        _, st = A.run(G, O_xy, O_att, O, D_xy, D_att, D, [dict(o=0, d=0, beta=beta, reach=comp.reach)], block=1500, batch=16, procs=inp.procs,
                      seed=draws(inp, comp)['seed'], group=draw_group(comp))
        return float(st['dsum'][0] / max(st['trips'][0], 1e-9))
    lo, hi = 0.05, 12.0; b = max(comp.beta, 0.1); tries = []
    for _ in range(10):
        L = length(b); tries.append((round(b, 3), round(L)))
        if abs(L - target) < 0.02 * target: break
        if L > target: lo = b
        else: hi = b
        b = (lo * hi) ** 0.5
    N.log(f'{comp.key}: decay {b:.3f}/km gives a mean trip of {L:.0f} m against {target:.0f} m (tries {tries})')
    return b, tries


# A person set down is present where they go (the orchestrator's round sixteen, item 1, 10 December 2026): the people the
# stops set down are placed in the cells where their walks from the stop end, and begin their walks about a centre there;
# in every cache key of the walks about a centre (mass_key holds the placing itself)
SET_DOWN = 'set down where their walks from the stop end'


def walks_from_stops(inp):
    """The people the stops set down a weekday, in the cells where their walks from the stop end (Inputs.set_down): (h, w).
    A stop inside a cell of the run that sets anyone down shares its people among the cells its class's walks from the
    stop end in (stop_shares); a stop whose walks join nothing or reach no destination, and a stop outside the cells of the
    run, keeps them in its own cell, where centre_mass counted them until round fifteen. Each class's stops, people set
    down and people kept at the stop are recorded (`inp.set_down_rec`, the report's setDown)."""
    S = inp.stops; e = inp.ends; a = np.asarray(S.day('alight'), np.float64); cls = np.asarray(S.cls)
    r = np.floor((S.xy[:, 1] - e.n0) / e.cell).astype(int); c = np.floor((S.xy[:, 0] - e.x0) / e.cell).astype(int)
    ok = (r >= 0) & (r < e.h) & (c >= 0) & (c < e.w) & (a > 0)
    run_ = np.zeros(len(a), bool); run_[ok] = np.asarray(inp.inner, bool)[r[ok], c[ok]]
    out = np.zeros(e.h * e.w); kept = np.where(ok & ~run_, a, 0.0); rec = {}
    for k in sorted(set(cls[run_].tolist())):
        if k not in inp.stop_walks: raise SystemExit(f"the people the {k} stops set down are present where their walks from the stop end: model.run names no walks of the class")
        comp, beta = inp.stop_walks[k]; i = np.nonzero(run_ & (cls == k))[0]
        placed, stay = stop_shares(inp, comp, beta, i, a[i])
        out += placed; kept[i] += stay
        rec[k] = {'stops': int(len(i)), 'setDown': round(float(a[i].sum()), 1), 'atTheStop': round(float(stay.sum()), 1)}
    np.add.at(out, r[ok] * e.w + c[ok], kept[ok])
    inp.set_down_rec = rec
    return out.reshape(e.h, e.w)


def stop_shares(inp, comp, beta, idx, a):
    """Where the walks from the stops `idx` (setting down `a` a weekday) end, as a stops component lays them: (the people
    placed in each 100 m cell (h * w,), each stop's people kept at the stop, whose walks join nothing or reach no
    destination). On each of the component's draws a k-th of a stop's people go to each destination in reach in proportion
    to its weight times exp(-beta d) on that draw's costs (assign.run's `matrix`, which reads them as run spreads the
    walks). Cached beside the loads, keyed as a load is."""
    G = inp.graph(comp.mode); dr = draws(inp, comp); k = int(dr['k']); S = inp.stops; e = inp.ends
    a = np.asarray(a, np.float64)
    key = N.digest(inp.stamp(), inputs_key(inp, comp.mode), comp.describe(), beta, A.NOISE, MARGIN_SPEED, ATTACH, dr, np.asarray(idx, np.int64), np.round(a, 6), SET_DOWN, 's1', *joins_key(inp, comp))
    d = os.path.join(N.work_dir(inp.city, inp.root), 'loads'); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{comp.key}.setdown-{key}.npz')
    if os.path.exists(path):
        z = np.load(path); return z['placed'], z['kept']
    t0 = time.time()
    D_xy, D, D_att = destinations(inp, comp, G)
    O_xy = S.xy[idx]; O_att = _stop_attach(inp, comp, idx); O = a[:, None]
    cell = np.floor((D_xy[:, 1] - e.n0) / e.cell).astype(np.int64) * e.w + np.floor((D_xy[:, 0] - e.x0) / e.cell).astype(np.int64)
    Dw = np.asarray(D[:, 0], np.float32).astype(np.float64)          # the weights as run reads them
    placed = np.zeros(e.h * e.w); kept = np.zeros(len(a))
    old = G.fastest; G.fastest = max(G.fastest, MARGIN_SPEED[comp.mode])
    try:
        for j in range(k):
            _, st = A.run(G, O_xy, O_att, O, D_xy, D_att, D, [dict(o=0, d=0, beta=beta, reach=comp.reach)], block=1500, batch=16, procs=inp.procs,
                          label=f'{comp.key}, set down (draw {j + 1} of {k})', seed=dr['seed'], group=draw_group(comp), matrix=True, draws=1, draw0=j)
            o, dj, f = st['matrix']; o = np.asarray(o, np.int64); dj = np.asarray(dj, np.int64); w = Dw[dj] * f
            tot = np.bincount(o, weights=w, minlength=len(a))
            placed += np.bincount(cell[dj], weights=a[o] * w / tot[o], minlength=e.h * e.w) / k
            kept += np.where(tot > 0, 0.0, a) / k
    finally:
        G.fastest = old
    np.savez(path, placed=placed, kept=kept)
    N.log(f'{comp.key}: the people {len(a):,} stops set down ({a.sum():,.0f} a weekday) placed where their walks from the stop end, '
          f'{kept.sum():,.0f} kept at the stop, {k} draws, {time.time() - t0:.0f} s')
    return placed, kept


def _stop_attach(inp, comp, idx):
    """Where the stops `idx` (indices into inp.stops) of a component's class join the walking network (stop_joins)."""
    idx = np.asarray(idx, np.int64); return stop_joins(inp, comp.cls, inp.stops.xy[idx], idx)


def stop_joins(inp, cls, xy, idx=None):
    """Where stops of a class at `xy` join the walking network: a train station's or a wharf's own doors, the nodes the bake
    lists for its entry (station_doors; `idx`, the stops' indices into inp.stops, names them), whatever their distance or
    level (round nineteen, item 1), each costing the walk from the station's platforms to it (door_price, door_from); one without them,
    the marked nodes within 400 m, at any level (round fifteen, mend 2), each free; a tram or bus stop, its marked nodes
    within 40 m with a link out of a tunnel (attach_marked), each free; else as a cell joins nearby."""
    G = inp.graph('walk'); net = inp.net
    on = getattr(inp, 'ends_at_doors', False)                     # the joins rule: the main piece and the places, for the marked nodes and the fall-back
    fb = dict(k=4, reach=60.0) | ({'among': 'reached'} if on else {}); kw = {'among': 'reached'} if on else {}
    if cls != 'rail':
        marked = np.nonzero(net.ntype == 2)[0]; return G.attach_marked(xy, marked, 40.0, k=4, fallback=fb, **kw)
    marked = np.nonzero(np.isin(net.ntype, (1, 3)))[0]; res = G.attach_marked(xy, marked, 400.0, k=12, fallback=fb, any_level=True, **kw)
    d = station_doors(inp) if idx is not None else {}; own = [(r, d[int(i)]) for r, i in enumerate(idx) if int(i) in d] if d else []
    if not own: return res
    nodes, cost = res; K = max([nodes.shape[1]] + [len(n) for _, n in own])
    nodes = np.pad(nodes, ((0, 0), (0, K - nodes.shape[1])), constant_values=-1); cost = np.pad(cost, ((0, 0), (0, K - cost.shape[1])), constant_values=np.inf)
    frm = door_from(inp); frag = getattr(inp, '_fragments', None)
    if frag is None: frag = inp._fragments = {}
    for r, n in own:
        nn, cc = (a[0] for a in G.attach_marked(xy[r:r + 1], n, np.inf, k=K, fallback=fb, any_level=True, **kw))
        door = (nn >= 0) & np.isin(nn, n)
        nodes[r], cost[r] = nn, np.where(door, door_price(net, np.maximum(nn, 0), frm.get(int(idx[r]), ('point', xy[r]))[1]), cc)
        frag[int(idx[r])] = (np.sort(n[~np.isin(n, nn)]), not door.any())      # the doors passed over off the pool, and whether it fell back
    return nodes, cost


def fragments(inp, idx):
    """Each rail stop among `idx` with doors (station_doors): (the doors the joins passed over, lying off the main piece and
    the place the stop's own nearest node lies on, whether the stop fell back to the nearest nodes of those, having no door
    left), as stop_joins found them: {stop index: (nodes, fellBack)}."""
    d = station_doors(inp); idx = [int(i) for i in np.asarray(idx, np.int64) if int(i) in d]
    todo = [i for i in idx if i not in (getattr(inp, '_fragments', None) or {})]
    if todo: stop_joins(inp, 'rail', inp.stops.xy[todo], np.array(todo, np.int64))
    return {i: inp._fragments[i] for i in idx}


def doors_on_fragments(inp, idx):
    """The rail stops among `idx` with a listed door passed over for lying off the main piece and their own place (round
    twenty, item 4: the orchestrator's decision on the review of bake25, 11 December 2026; Box Hill's one door lay on a
    fragment and its walks began at three ordinary nodes beside it): {stop id: {name, listed (its doors outside the gates),
    lost (how many were passed over), doors (their node keys), fellBack (whether it joined the nearest nodes, as a cell
    does, having no door left)}}."""
    S = inp.stops; d = station_doors(inp); key = np.asarray(inp.net.nkey)
    return {str(S.id[i]): {'name': str(S.name[i]), 'listed': int(len(d[i])), 'lost': int(len(n)), 'doors': sorted(int(key[x]) for x in n), 'fellBack': bool(fell)}
            for i, (n, fell) in fragments(inp, idx).items() if len(n)}


DOORS = 'priced2'   # a station's riders leave by its doors (round nineteen, item 1), each priced from the nearest platform (round twenty, item 1)
DOOR_FACTOR = 1.0 + A.NOISE / 2     # what a street's metre costs on an average draw: the walk inside a station neither dearer nor cheaper than the street
PLATFORMS_FIELD = 'platforms'       # the bake's stations.json: each train station's platforms, each a list of [east, north] in the bake's metres (N's city13)


def door_metres(net, nodes, frm):
    """The straight line from what a station's doors are priced from (`frm`: an (x, y) point, or its platforms as one
    shapely geometry, a door's nearest point of them) to each door `nodes`, in metres."""
    nodes = np.asarray(nodes, np.int64)
    if isinstance(frm, shapely.Geometry): return np.asarray(shapely.distance(shapely.points(net.nx[nodes], net.ny[nodes]), frm), float)
    m = np.asarray(frm, float)
    return np.hypot(net.nx[nodes] - m[0], net.ny[nodes] - m[1])


def door_price(net, nodes, frm):
    """What leaving by each door costs a station's rider, in metres of level walking as any join is: the straight line from
    the nearest point of the station's platforms to the door (door_metres), riders taking the carriage nearest their way
    out, times a street's average metre (DOOR_FACTOR; round twenty, item 1: the orchestrator's decision on the review of
    bake25, 11 December 2026). C2's 1.15 from the platforms' middle had let no door beyond a nearer one win, Parliament's at
    Collins and Spring Streets taking none of 49,414 walks, and had made a door above the middle nearly free, Melbourne
    Central's La Trobe Street doors taking 29.5%."""
    return DOOR_FACTOR * door_metres(net, nodes, frm)


def platform_shape(platforms, station='a station'):
    """A station's platforms as the bake lists them as one shapely geometry. Each is a list of [east, north] in the bake's
    metres, the frame of the network's nodes (N's city13, to a tenth of a metre): a closed list of four or more points an
    outline, whose area is the platform's, two or more a line (a walked way on an open platform, or the map's line), one a
    point. A platform that cannot be read as [east, north] pairs (an odd count of numbers, a point of one number or of
    three), a number that is not finite, or an outline that crosses itself stops the run, naming the station (`station`;
    round twenty-one, item 5: the review of round twenty, 7c)."""
    parts = []
    for k, pl in enumerate(platforms):
        where = f"{station}: platform {k + 1} of the bake's stations.json"
        try: xy = np.asarray(pl, float)
        except (TypeError, ValueError): xy = None
        if xy is not None and xy.ndim == 1 and xy.size % 2 == 0: xy = xy.reshape(-1, 2)
        if xy is None or xy.ndim != 2 or xy.shape[1] != 2: raise SystemExit(f'{where} is not a list of [east, north] pairs: {str(pl)[:80]}')
        if not np.isfinite(xy).all(): raise SystemExit(f'{where} holds a number that is not finite: {str(pl)[:80]}')
        if len(xy) >= 4 and np.array_equal(xy[0], xy[-1]):
            if not shapely.LinearRing(xy).is_simple: raise SystemExit(f'{where} is an outline that crosses itself: {str(pl)[:80]}')
            parts.append(shapely.Polygon(xy))
        elif len(xy) >= 2: parts.append(shapely.LineString(xy))
        elif len(xy) == 1: parts.append(shapely.Point(xy[0]))
    return shapely.union_all(parts) if parts else None


def station_platforms(inp):
    """Each rail stop's platforms as the bake's city/stations.json lists them for its entry (PLATFORMS_FIELD; the entry
    station_doors reads): {stop index: [[east, north], ...] each platform}; a stop whose entry lists none is missing here."""
    station_doors(inp)
    return getattr(inp, '_station_platforms', {})


def door_from(inp):
    """What each rail stop with doors (station_doors) is priced from: {stop index: ('platforms', its platforms as one
    geometry) where the bake lists them, else ('middle', (x, y)) where the timetable or the map gives its platforms (their
    middle, platforms.py; read only for such a stop)}; a stop missing here is priced from its point (from_point)."""
    got = getattr(inp, '_door_from', None)
    if got is not None: return got
    d = station_doors(inp); P = station_platforms(inp); out = {}
    for i in d:
        g = platform_shape(P[i], f'{inp.stops.name[i]} ({inp.stops.id[i]})') if P.get(i) else None
        if g is not None and not g.is_empty: out[i] = ('platforms', g)
    if any(i not in out for i in d):
        m = door_middles(inp)
        out |= {i: ('middle', m[i]) for i in d if i not in out and i in m}
    inp._door_from = out
    return out


def door_middles(inp):
    """The platforms' middle of each rail stop with doors (station_doors) whose source lists its platforms (platforms.py):
    {stop index: (x, y)}; door_from takes it for a stop whose platforms the bake does not list."""
    got = getattr(inp, '_door_middles', None)
    if got is not None: return got
    d = station_doors(inp); out = {}
    if d:
        P = Pf.platforms(inp.city, getattr(inp, 'root', None) or N.ROOT, inp.stops, s_feeds(inp), inp.ends.grid.fwd)
        out = {i: Pf.middle(P[i]) for i in d if i in P}
    inp._door_middles = out
    return out


def from_point(inp, idx):
    """The names of the rail stops among `idx` with doors whose platforms neither the bake nor the source gives: priced
    from their point."""
    S = inp.stops; d = station_doors(inp); f = door_from(inp)
    return sorted({str(S.name[i]) for i in np.asarray(idx, np.int64) if int(i) in d and int(i) not in f})


def from_middle(inp, idx):
    """The names of the rail stops among `idx` with doors whose platforms the bake does not list: priced from their
    platforms' middle (round twenty, item 1)."""
    S = inp.stops; f = door_from(inp)
    return sorted({str(S.name[i]) for i in np.asarray(idx, np.int64) if f.get(int(i), ('',))[0] == 'middle'})


def s_feeds(inp):
    """S's stations (shared/movement/CITY/stations.json): {station id: the ids its feeds list}."""
    got = getattr(inp, '_s_feeds', None)
    if got is not None: return got
    out = {}; src = os.path.join(getattr(inp, 'root', None) or N.ROOT, 'shared', 'movement', inp.city, 'stations.json')
    if os.path.exists(src):
        with open(src, encoding='utf-8') as f: entries = json.load(f).get('stations') or []
        for s in entries: out[str(s['id'])] = sorted({str(i) for fd in s.get('feeds') or [] for i in fd.get('ids') or []})
    inp._s_feeds = out
    return out


def station_doors(inp):
    """Each rail stop's own doors, the nodes the bake lists for its entry in city/stations.json (round nineteen, item 1: the
    orchestrator's decision on the review of bake24, 11 December 2026; the 400 m rule had sent a third of Flinders Street's
    riders out of Town Hall Station's Swanston Street entrance): {stop index: walking nodes}. A stop's entry is the one of
    its id, else the one whose feeds list it (S's shared/movement/CITY/stations.json: Sydney's wharves are the timetable's
    stops, each wharf one entry). The network's node keys are 32 bits and a few name two nodes (1,688 of Melbourne's on
    city10, a median 28 km apart; Ginifer Station's entry lists one whose other node is 62.5 km off): a key naming several
    nodes is the one nearest the stop. A stop without an entry, or whose entry's nodes the walking network lacks, is left
    out: it joins by the 400 m rule and is named in the report (without_doors). A door the bake left inside a station's fare
    gates, which only marked links meet, or in a piece they cut off (assign.Graph's inside and cut) is left out of the
    stop's doors and named (doors_left: item 5, the orchestrator's decision of 11 December 2026)."""
    got = getattr(inp, '_station_doors', None)
    if got is not None: return got
    out = {}; left = {}; plats = {}; path = os.path.join(getattr(inp, 'net_path', None) or '', 'stations.json')
    baked = {}; lists = {}
    if getattr(inp, 'net_path', None) and os.path.exists(path):
        with open(path, encoding='utf-8') as f: rows = json.load(f)
        baked = {str(e['id']): [int(k) for k in e.get('nodes') or []] for e in rows}; lists = {str(e['id']): e.get(PLATFORMS_FIELD) or [] for e in rows}
    if baked:
        feeds = {}
        for s, ids in s_feeds(inp).items():
            for i in ids: feeds.setdefault(i, set()).add(s)
        S = inp.stops; G = inp.graph('walk'); walk = G.nodes; order = np.argsort(np.asarray(inp.net.nkey), kind='stable'); keys = np.asarray(inp.net.nkey)[order]
        for i in np.nonzero(np.asarray(S.cls) == 'rail')[0]:
            sid = str(S.id[i]); e = baked.get(sid); eid = sid
            if e is None:
                cand = sorted(x for x in feeds.get(sid, ()) if x in baked)
                e, eid = (baked[cand[0]], cand[0]) if len(cand) == 1 else (None, None)
            if not e: continue
            if lists.get(eid): plats[int(i)] = lists[eid]
            e = np.array(sorted(set(e)), np.int64); lo, hi = np.searchsorted(keys, e, 'left'), np.searchsorted(keys, e, 'right')
            n = np.array([r[np.argmin(np.hypot(inp.net.nx[r] - S.xy[i, 0], inp.net.ny[r] - S.xy[i, 1]))] for r in (order[a:b] for a, b in zip(lo, hi)) if len(r)], np.int64)
            n = np.unique(n); gone = sorted((int(inp.net.nkey[x]), 'inside' if G.inside[x] else 'cut off') for x in n if G.inside[x] or G.cut[x])
            if gone: left[int(i)] = gone
            n = n[np.isin(n, walk) & ~G.cut[n]]
            if len(n): out[int(i)] = n
    inp._station_doors = out; inp._doors_left = left; inp._station_platforms = {i: p for i, p in plats.items() if i in out}
    return out


def doors_left(inp, idx):
    """The rail stops among `idx` whose listed doors the walking graph leaves out (item 5): {stop id: {name, doors: [[node
    key, 'inside' (only links inside a station's fare gates meet it) or 'cut off' (in a piece they cut off)], ...]}}."""
    station_doors(inp); left = getattr(inp, '_doors_left', {}); S = inp.stops
    return {str(S.id[i]): {'name': str(S.name[i]), 'doors': [list(x) for x in left[int(i)]]} for i in np.asarray(idx, np.int64) if int(i) in left}


def without_doors(inp, idx):
    """The names of the rail stops among `idx` that join by the 400 m rule, the bake listing no doors for them, or none
    outside a station's fare gates (doors_left)."""
    S = inp.stops; d = station_doors(inp)
    return sorted({str(S.name[i]) for i in np.asarray(idx, np.int64) if S.cls[i] == 'rail' and int(i) not in d})


def joins_key(inp, comp):
    """What a stops component's joins rest on beyond the network and the stops: each rail stop's doors, by its id, and what
    they are priced from: its platforms as the bake lists them, else their middle, each to a tenth of a metre, else None for
    a stop priced from its point."""
    if getattr(comp, 'cls', None) != 'rail': return []
    S = inp.stops; k = np.asarray(inp.net.nkey); f = door_from(inp); P = station_platforms(inp)
    at = lambda i: ['platforms', [np.round(np.asarray(p, float), 1).tolist() for p in P[i]]] if f.get(i, ('',))[0] == 'platforms' else \
        ['middle', np.round(f[i][1], 1).tolist()] if i in f else None
    return [DOORS, DOOR_FACTOR, N.digest([[str(S.id[i]), sorted(int(x) for x in k[n]), at(i)] for i, n in sorted(station_doors(inp).items())])]


def door_split(inp, idx, firsts, columns):
    """Each rail station's walks a weekday and their split among the nodes they begin at (round nineteen, item 2: the
    orchestrator asked the report to give it, the split moving with a few metres): {stop id: {name, walks, from (platforms:
    the nearest point of those the bake lists; middle: their middle; point; rule: the 400 m rule's joins; or nodes: the
    nearest nodes, every door lying on a fragment, doors_on_fragments), doors: [[node key, metres from what it is priced
    from (the stop's point for the rule's joins and the nearest nodes), share], ...] most first}}. `idx` the laid stops' indices into inp.stops, in the order they were laid; `firsts` assign.run's
    (origin, node, trips by column); `columns` the load's, a weekday's being those of the day's bands."""
    S = inp.stops; d = station_doors(inp); fr = door_from(inp); key = np.asarray(inp.net.nkey); net = inp.net
    fell = {i for i, (_, f) in fragments(inp, idx).items() if f}
    wk = np.array([1.0 if c.split('.')[0] in BANDS else 0.0 for c in columns])
    o, node, val = firsts; w = np.asarray(val, np.float64) @ wk; out = {}
    for q in np.unique(o):
        i = int(idx[q]); f = (o == q) & (w > 0); tot = float(w[f].sum())
        if tot <= 0: continue
        how, at = ('nodes', S.xy[i]) if i in fell else fr.get(i, ('point' if i in d else 'rule', S.xy[i])); ns = node[f]; ws = w[f]; od = np.lexsort((key[ns], -ws)); dm = door_metres(net, ns, at)
        out[str(S.id[i])] = {'name': str(S.name[i]), 'walks': round(tot, 1), 'from': how,
                             'doors': [[int(key[ns[j]]), round(float(dm[j]), 1), round(float(ws[j] / tot), 4)] for j in od]}
    return out


def inputs_key(inp, mode):
    """What every cached load and decay of a mode rests on beyond the network and the trip ends (`Inputs.stamp`): what its
    routes cost, as its graph has them (every constant of walk_costs, ride_costs and push_gaps), and the survey totals the
    origins' trips and the decays' targets are drawn from (the city's totals.json, and Melbourne's, whose VISTA Sydney
    borrows). The review of 8 December: a change to either had left the old loads in use."""
    G = inp.graph(mode)
    files = []
    for c in sorted({inp.city, 'melbourne'}):
        with open(os.path.join(inp.root, 'shared', 'movement', c, 'totals.json'), 'rb') as f: files.append(hashlib.sha256(f.read()).hexdigest())
    return [N.digest(G.src, G.dst, G.link, G.cost)] + files


def mass_key(inp, comp):
    """What a cells component's origins weigh, for the caches: a change to the visitors' counts, a default or a survey's rate
    lays the loads and finds the decays afresh."""
    if comp.kind != 'cells': return None
    return N.digest(np.round(inp.origin_mass(comp), 6), *([np.round(inp.dest(comp), 6), BALANCE] if comp.balanced else []))


def load(inp, comp, beta=None, force=False):
    """A component's loads (links, 2, columns) and what describes them, from the cache where it can."""
    beta = comp.beta if beta is None else beta; dr = draws(inp, comp)
    key = N.digest(inp.stamp(), inputs_key(inp, comp.mode), comp.describe(), beta, A.NOISE, MARGIN_SPEED, ATTACH, 'v6', dr, mass_key(inp, comp),
                   *([N.digest(inp.leisure()[0]), PATH_ATTACH_M, STROLL] if uses_paths(comp) else []),
                   *([N.digest(inp.mall_cells()[0], Ml.RULE)] if comp.indoor else []),
                   *([inp.centre_knots, CENTRE_REACH_M, 'rate1'] if comp.part else []),
                   *([SET_DOWN] if getattr(comp, 'origin', None) == 'centre' else []),      # round sixteen, item 1 (round fifteen's mend 1 before)
                   *(['unjoined1'] if comp.balanced else []),      # the record counts the origins joining nothing (round twelve)
                   *(joins_key(inp, comp) if comp.kind == 'stops' else []))     # a rail stop's own doors (round nineteen)
    d = os.path.join(N.work_dir(inp.city, inp.root), 'loads'); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{comp.key}-{key}.npy'); mpath = path[:-4] + '.json'
    if os.path.exists(path) and os.path.exists(mpath) and not force:
        with open(mpath) as f: info = json.load(f)
        return np.load(path, mmap_mode='r'), info
    t0 = time.time(); G = inp.graph(comp.mode)
    D_xy, D, D_att = destinations(inp, comp, G)
    info = {'component': comp.key, 'beta': beta, 'reach': comp.reach, 'version': inp.net.version, 'draws': dr}
    pairs = None; rail_stops = comp.kind == 'stops' and comp.cls == 'rail'
    if comp.kind == 'stops':
        S = inp.stops; sel = (S.cls == comp.cls)
        cols, O = [], []
        for b in BAND_KEYS:
            for what in ('alight', 'board'):
                O.append(S.band(what, b)); cols.append(dict(o=len(cols), d=0, beta=beta, reach=comp.reach))
        O = np.column_stack(O)
        r = np.clip(((S.xy[:, 1] - inp.ends.n0) // 100).astype(int), 0, inp.ends.h - 1); c = np.clip(((S.xy[:, 0] - inp.ends.x0) // 100).astype(int), 0, inp.ends.w - 1)
        sel &= inp.inner[r, c] & (O.sum(1) > 0)
        O_xy, O = S.xy[sel], O[sel]
        O_att = _stop_attach(inp, comp, np.nonzero(sel)[0])
        if comp.cls == 'rail':           # round nineteen, item 1: the stations the bake lists no doors for, named
            info['withoutDoors'] = without_doors(inp, np.nonzero(sel)[0])
            if info['withoutDoors']: N.log(f"{comp.key}: by the 400 m rule, the bake listing no doors for them outside the gates: {', '.join(info['withoutDoors'])}")
            info['doorsLeftOut'] = doors_left(inp, np.nonzero(sel)[0])        # item 5: doors inside a station's fare gates, or cut off by them
            if info['doorsLeftOut']: N.log(f"{comp.key}: doors left out, inside the gates or cut off by them: " + '; '.join(f"{v['name']} {', '.join(f'{k} {w}' for k, w in v['doors'])}" for v in info['doorsLeftOut'].values()))
            info['fromPoint'] = from_point(inp, np.nonzero(sel)[0])          # item 2: their doors priced from the stop's point
            if info['fromPoint']: N.log(f"{comp.key}: doors priced from the stop's point, the source listing no platforms for them: {', '.join(info['fromPoint'])}")
            info['doorsOnFragments'] = doors_on_fragments(inp, np.nonzero(sel)[0])     # round twenty, item 4: doors passed over off the main piece
            if info['doorsOnFragments']: N.log(f"{comp.key}: doors on fragments, passed over: " + '; '.join(
                f"{v['name']} {v['lost']} of {v['listed']}{', fell back to the nearest nodes' if v['fellBack'] else ''}" for v in info['doorsOnFragments'].values()))
            info['fromMiddle'] = from_middle(inp, np.nonzero(sel)[0])        # round twenty, item 1: the bake listing no platforms for them
            if info['fromMiddle']: N.log(f"{comp.key}: doors priced from the platforms' middle, the bake listing no platforms for them: {len(info['fromMiddle'])} stations")
        info['columns'] = [f'{b}.{w}' for b in BAND_KEYS for w in ('alight', 'board')]
        info['origins'] = int(sel.sum()); info['mass'] = O.sum(0).round(1).tolist()
        block = 1500
    else:
        m = inp.origin_mass(comp)
        O_xy, O = _aggregate(m, inp.X, inp.Y, comp.res); O = O[:, None]
        O_att = join_ends(inp, G, O_xy, comp.res)
        cols = [dict(o=0, d=0, beta=beta, reach=comp.reach)]
        if comp.kind == 'pairs':
            pz, pinfo = _pairs(inp, comp, O_xy, D_xy); pairs = [pz]; cols[0]['pair'] = 0; info['pairs'] = pinfo
        info['columns'] = ['day']; info['origins'] = int(len(O)); info['mass'] = [round(float(O.sum()), 1)]
        block = 1500 if comp.reach <= 2500 else 3000
    lim = comp.reach * (1 + A.NOISE / 2) + 600
    old = G.fastest; G.fastest = max(G.fastest, MARGIN_SPEED[comp.mode])
    present, w = O[:, 0].copy(), None          # the people present at each origin, before the balance
    try:
        indoor = None
        if comp.indoor:             # shops under one roof are one place: the walks between two places of one centre made inside it
            unit = inp.mall_cells()[0]; uo, co = Ml.of(O_xy, unit, inp.ends, cells=True); ud, cd = Ml.of(D_xy, unit, inp.ends, cells=True)
            indoor = (uo, ud, co, cd)          # with the cells, a cell's walk to itself told apart
        kw = dict(block=block, batch=16, procs=inp.procs, pairs=pairs, arrivals=bool(getattr(comp, 'stroll', False)), indoor=indoor,
                  per_origin=comp.part == 'fit', seed=dr['seed'], group=draw_group(comp)) | ({'firsts': True} if rail_stops else {})
        if comp.balanced:           # held at both ends: each draw's trips balanced on its decays, then laid as balanced
            w = inp.centre_share(O_xy, comp.part) if comp.part else None       # one balance, two parts (decision 10)
            L, st, O, whole, info['balance'] = lay_balanced(inp, G, O_xy, O_att, O, D_xy, D_att, D, cols, dr['k'], w, comp.key, kw)
            if comp.part:
                info['balance']['part'] = {'of': comp.part, 'knots': inp.centre_knots, 'sent': round(float(O[:, 0].sum()), 1),
                                           'share': round(float(O[:, 0].sum()) / max(float(whole.sum()), 1e-9), 4)}
            r = np.clip(((O_xy[:, 1] - inp.ends.n0) // inp.ends.cell).astype(int), 0, inp.ends.h - 1)
            c = np.clip(((O_xy[:, 0] - inp.ends.x0) // inp.ends.cell).astype(int), 0, inp.ends.w - 1)
            k = inp.cidx[r, c]; s = np.bincount(np.where(k >= 0, k, len(inp.codes)), weights=O[:, 0], minlength=len(inp.codes) + 1)
            info['balance']['sentByCouncil'] = {str(inp.codes[i]): round(float(s[i]), 1) for i in range(len(inp.codes)) if s[i] > 0}
        else:
            L, st = A.run(G, O_xy, O_att, O, D_xy, D_att, D, cols, label=comp.key, draws=dr['k'], **kw)
    finally:
        G.fastest = old
    if getattr(comp, 'stroll', False):        # the walk along the paths, from where each walk to them ends
        L2, st2, how = stroll(inp, comp, st['arrive'][0][-len(inp.leisure()[2]):], st)     # the paths' points come last
        info['legs'] = how
        if L2 is not None:
            L = L + L2; st['dsum'] = st['dsum'] + st2['dsum']
    if rail_stops: info['doors'] = door_split(inp, np.nonzero(sel)[0], st['firsts'], info['columns'])       # round nineteen, item 2
    info['trips'] = st['trips'].round(1).tolist(); info['lost'] = st['lost'].round(1).tolist()
    info['unjoined'] = np.asarray(st.get('unjoined', np.zeros(len(cols))), np.float64).round(1).tolist()      # origins that join nothing
    if comp.indoor: info['indoor'] = st['indoor'].round(1).tolist(); info['indoorCell'] = st['indoorCell'].round(1).tolist()
    if comp.part == 'fit':          # where the fitted scale holds in full: the people present, the walks sent and laid from them
        info['rate'] = rate_record(w, present, O[:, 0], st['laidO'][:, 0], cells=cell_of(inp.ends, O_xy))
    info['meanKm'] = (st['dsum'] / np.maximum(st['trips'], 1e-9) / 1000).round(3).tolist()
    h = st['hist'].sum(0); c = np.cumsum(h) / max(h.sum(), 1e-9)
    info['medianM'] = float(np.interp(0.5, c, A.BINS[1:])) if h.sum() > 0 else None
    info['seconds'] = round(time.time() - t0, 1)
    np.save(path, L)
    with open(mpath, 'w') as f: json.dump(info, f, indent=1)
    N.log(f"{comp.key}: {info['origins']:,} origins, trips {sum(info['trips']):,.0f}, lost {sum(info['lost']):,.0f}, joining nothing {sum(info['unjoined']):,.0f}, {info['seconds']} s")
    return np.load(path, mmap_mode='r'), info


def cell_of(ends, xy):
    """Each point's cell of the trip ends' grid, as one number (row times the grid's width plus column)."""
    r = np.floor((np.asarray(xy)[:, 1] - ends.n0) / ends.cell).astype(np.int64); c = np.floor((np.asarray(xy)[:, 0] - ends.x0) / ends.cell).astype(np.int64)
    return r * ends.w + c


def rate_record(w, present, sent, laid, cells=None):
    """The walks about a centre where the fitted scale holds in full (w, each origin's share at the fitted scale, one): the
    cells, the people present there, the walks the balance sends from them and the walks laid from them on the network (not
    those made inside a shopping centre), at scale one. A cell counts once, whatever its origins (`cells`, each origin's cell:
    round fifteen's stops were origins of their own). model.rate_faults reads the cells and the people present a second way."""
    full = np.asarray(w) >= 1.0
    return {'cells': int(len(np.unique(np.asarray(cells)[full])) if cells is not None else full.sum()), 'present': round(float(np.asarray(present)[full].sum()), 1), 'sent': round(float(np.asarray(sent)[full].sum()), 1),
            'laid': round(float(np.asarray(laid)[full].sum()), 1),
            'what': 'the cells whose people present within 800 m are at or above the knots\' lower quartile (the fitted scale in full): '
                    'the people present there, the walks the balance sends from them and the walks laid from them on the network, at scale one'}


BALANCE = {'tries': 500, 'tol': 0.01, 'floor': 1e-6}   # the draws held to at most their share: at most this many rounds, within 1%, factors held above the floor


def lay_balanced(inp, G, O_xy, O_att, O, D_xy, D_att, D, cols, k, w, label, kw):
    """A component held at both ends as the mean of k draws, each balanced on its own draw's decays and laid as balanced on
    the same draw (balance, assign.run's draw0). Each laying holds every destination to at most its share and every origin
    to at most its mass, so their mean does; a balance on the mean of the draws' decays, laid on each draw's own, would not
    be what was balanced, since a draw spreads each origin's walks by its own costs. The walks about a centre's two parts
    take the same draws and the same balances (kept on `inp` for the second part and for the walks laid again when the
    knots move), each laying its share `w` of what each origin sends, so that the parts sum to the whole whatever the knots.
    An origin that joins nothing is sent nothing; its walks, its mass (its part's share of it), are counted in the stats'
    `unjoined`, as assign.run counts every other component's (the orchestrator's item 5 on round twelve, 10 December 2026).
    Returns (loads, stats, each origin's walks sent (the mean over the draws; its part where `w` is given), the whole's, the
    balance's record)."""
    cache = inp.__dict__.setdefault('_balanced', {})
    tag = (kw['group'], kw['seed'], float(cols[0]['beta']), N.digest(O, D, O_xy, D_xy))
    L = st = None; sent = np.zeros(len(O)); whole = np.zeros(len(O)); hows = []
    for j in range(k):
        if (tag, j) not in cache:
            cache[(tag, j)] = balance(G, O_xy, O_att, O, D_xy, D_att, D, cols, kw['block'], kw['procs'], f'{label} (draw {j + 1} of {k})',
                                      seed=kw['seed'], group=kw['group'], draw=j)
        Oj, Dj, how = cache[(tag, j)]
        whole += Oj[:, 0]
        if w is not None: Oj = Oj * w[:, None]
        Lj, sj = A.run(G, O_xy, O_att, Oj, D_xy, D_att, Dj, cols, label=f'{label} (draw {j + 1} of {k})', draws=1, draw0=j, **kw)
        L = Lj.astype(np.float64) if L is None else L + Lj
        st = {q: np.array(v, np.float64) for q, v in sj.items()} if st is None else {q: st[q] + sj[q] for q in st}
        sent += Oj[:, 0]; hows.append(how)
    mean = lambda q, nd=1: round(float(np.mean([h[q] for h in hows])), nd)
    none = O_att[0][:, 0] < 0
    st = {q: v / k for q, v in st.items()}
    st['unjoined'] = np.array([float((np.asarray(O, np.float64)[none, c['o']] * (1.0 if w is None else np.asarray(w, np.float64)[none])).sum()) for c in cols])
    rec = {'draws': k, 'rounds': max(h['rounds'] for h in hows), 'share': mean('share', 4), 'mass': hows[0]['mass'], 'sent': mean('sent'),
           'unmade': mean('unmade'), 'unreached': mean('unreached'), 'unjoined': mean('unjoined'), 'drawsAtShare': mean('drawsAtShare', 4), 'drawsBelowHalf': mean('drawsBelowHalf', 4),
           'factorsAtFloor': mean('factorsAtFloor', 4), 'pairs': int(round(np.mean([h['pairs'] for h in hows]))), 'byDraw': hows}
    return (L / k).astype(np.float32), st, (sent / k)[:, None], whole / k, rec


def balance(G, O_xy, O_att, O, D_xy, D_att, D, cols, block, procs, label='', seed=SEED, group='', draw=0):
    """A component held at both ends (the orchestrator's decision 9 of 8 December 2026): each origin sends at most its mass,
    each destination draws at most its share of all that is sent (its weight over the weight of every destination any origin
    reaches), and the trips between them follow each origin's mass times each destination's weight times the decay. A factor
    on each destination, at first one, is lowered in turn wherever the destination draws more than its share, until none
    does by more than 1% (or its factor reaches the floor); a factor is never raised, so a place that draws less than its
    share keeps what its neighbours send it. Where an origin's mass is more than the destinations in its reach can draw (a
    hospital's staff and the one cafe beside it), the draws are kept to their share and the walks beyond them are not made.
    Equality at both ends (Furness's method) was tried first and set aside: where a place's neighbours within reach send
    less than its share, its factor rose without end (on Sydney's centre a third of the factors reached a million and a
    tenth the floor, after 60 rounds), while the draws held to at most their share come down to it from above and send the
    same walks within 0.1% (on Sydney's centre all 500 rounds run, the draws still above their share being those whose
    walkers reach nothing else, and the walks sent change by 0.03% between the 200th round and the 500th). An origin that
    joins nothing reaches nothing and is sent nothing: its mass is counted apart (`unjoined`), not with the origins that
    join the network and reach no destination (`unreached`, "with nothing in reach"). Returns the origins' masses and the
    destinations' weights that a production-held run (assign.run, on the same perturbed costs: the same seed, group and
    draw) lays as balanced, and what was found."""
    from scipy.sparse import csr_matrix as _csr
    _, st = A.run(G, O_xy, O_att, O, D_xy, D_att, D, cols, block=block, batch=16, procs=procs, label=label + ' (decays)', matrix=True,
                  seed=seed, group=group, draws=1, draw0=draw)
    oi, dj, f = st['matrix']
    F = _csr((f, (oi, dj)), shape=(len(O), len(D)))
    o, d = O[:, 0].astype(np.float64), D[:, 0].astype(np.float64)
    ro = np.asarray(F.sum(1)).ravel() > 0; rd = np.asarray(F.sum(0)).ravel() > 0; joined = O_att[0][:, 0] >= 0
    share = float(o[ro].sum()) / max(float(d[rd].sum()), 1e-12); C = share * d * rd       # each destination's share of all sent
    b = np.ones(len(d)); rounds = 0
    for rounds in range(1, BALANCE['tries'] + 1):
        R = F @ (d * b); q = np.where(R > 0, o / np.where(R > 0, R, 1), 0)
        inn = d * b * (F.T @ q)
        over = (inn > C * (1 + BALANCE['tol'])) & (b > BALANCE['floor'])
        if not over.any(): break
        b = np.where(over, np.maximum(b * C / np.where(inn > 0, inn, 1), BALANCE['floor']), b)
    R = F @ (d * b); q = np.where(R > 0, o / np.where(R > 0, R, 1), 0); inn = d * b * (F.T @ q)
    above = inn > C * (1 + BALANCE['tol'])
    cap = np.where(above, C / np.where(inn > 0, inn, 1), 1.0)          # a draw still above its share kept to it
    w = d * b * cap
    sent = o * np.where(R > 0, (F @ w) / np.where(R > 0, R, 1), 0)
    drawn = inn * cap
    over = float((inn - C)[above].sum())
    how = {'rounds': rounds, 'share': round(share, 4), 'mass': round(float(o.sum()), 1),
           'sent': round(float(sent.sum()), 1), 'unmade': round(over, 1), 'unreached': round(float(o[~ro & joined].sum()), 1),
           'unjoined': round(float(o[~joined].sum()), 1),
           'drawsAtShare': round(float((np.abs(drawn[rd] / C[rd] - 1) < 0.05).mean()), 4),
           'drawsBelowHalf': round(float((drawn[rd] < 0.5 * C[rd]).mean()), 4),
           'factorsAtFloor': round(float((b[rd] <= BALANCE['floor'] * 1.0001).mean()), 4), 'pairs': int(F.nnz)}
    N.log(f"{label}: balanced in {how['rounds']} rounds, {how['sent']:,.0f} of {how['mass']:,.0f} sent, {how['unmade']:,.0f} beyond the draws' share, "
          f"{how['unreached']:,.0f} with nothing in reach, {how['unjoined']:,.0f} joining nothing; {how['drawsAtShare']:.0%} of draws within 5% of their share, {how['drawsBelowHalf']:.0%} below half of it, "
          f"{how['factorsAtFloor']:.0%} of factors at the floor")
    O2 = np.where(o > 0, sent, 0)[:, None]       # an origin's draws are its own, whatever else is sent (assign.draw_key)
    return O2, w[:, None], how


PATH_ATTACH_M = 150.0    # metres: a path's node joins the nearest of the points within this (leisure.points)
STROLL = {'lo': 0.01, 'hi': 12.0, 'sample': 500, 'seed': 7, 'tries': 12, 'tol': 0.02}    # the walk along the paths' decay, found by halving


def uses_paths(comp):
    return any(name == 'paths' for name, _ in comp.dest)


def destinations(inp, comp, G):
    """A component's destinations: (xy, weights (n, 1), attachments). Cells of G's arrays join the network at their nearest
    nodes; the points on the paths walked for their own sake join it at the paths' own nodes (leisure.py), weighted by their
    metres of path times the component's weight for them."""
    Dg = inp.dest(comp); nz = Dg > 0
    D_xy = np.column_stack([inp.X[nz], inp.Y[nz]]); D = Dg[nz][:, None]
    D_att = join_ends(inp, G, D_xy, 100)
    pw = sum(w for name, w in comp.dest if name == 'paths')
    if pw:
        _, _, pxy, pm, pnodes = inp.leisure()
        pa = G.attach_marked(pxy, pnodes, PATH_ATTACH_M, k=ATTACH[100]['k'], fallback=ATTACH[100])
        D_xy = np.concatenate([D_xy, pxy]); D = np.concatenate([D, (pw * pm)[:, None]])
        D_att = (np.concatenate([D_att[0], pa[0]]), np.concatenate([D_att[1], pa[1]]))
    return D_xy, D, D_att


def stroll(inp, comp, arrive, st1):
    """The walk along the paths walked for their own sake (the orchestrator's decision of 8 December 2026): each walk the
    component lays from a home to a point on the paths carries on from that point to another point of them by the shortest
    way, spread by each point's metres of path and a decay found so that the walk to the paths and the walk on from them
    come to the survey's mean length for the component's purposes (components.trip_length). Where the paths run on, the
    shortest way keeps to them; from a pocket park it takes the streets to the next. Kept to the paths alone (the walking
    graph cut to them), Sydney's walk on from the nearest reached 143 m at most against the 640 m wanted: the paths nearest
    most homes are a small park's.
    The walk to the paths goes to the nearest of them (components.NEAREST_PATHS): at the published decay for a walk for
    recreation (Iacono et al. 2008, 0.7 a km) it came to 2,047 m in Sydney, twice the survey's 971 m, and left nothing to
    walk along them. Returns (load or None, its stats, what was found)."""
    target, basis = Cm.trip_length(inp.city, comp, inp.root)
    trips = float(st1['trips'][0]); approach = float(st1['dsum'][0]) / max(trips, 1e-9)
    how = {'survey': {'meanM': round(float(target), 1), 'basis': basis}, 'approach': {'beta': comp.beta, 'meanM': round(approach, 1), 'trips': round(trips, 1)}}
    want = target - approach
    if want <= 0 or trips <= 0:
        how['stroll'] = {'meanM': 0.0, 'why': 'the walk to the paths alone is as long as the survey\'s'}; return None, None, how
    P, _, pxy, pm, pnodes = inp.leisure()
    G = inp.graph(comp.mode); dr = draws(inp, comp); grp = draw_group(comp) + ' on from the paths'
    att = G.attach_marked(pxy, pnodes, PATH_ATTACH_M, k=ATTACH[100]['k'], fallback=ATTACH[100])
    D = pm[:, None]; go = arrive > 0
    rng = np.random.default_rng(STROLL['seed']); idx = np.nonzero(go)[0]
    pick = rng.choice(idx, min(STROLL['sample'], len(idx)), replace=False, p=arrive[idx] / arrive[idx].sum()) if len(idx) else idx

    def length(b):
        _, s = A.run(G, pxy[pick], (att[0][pick], att[1][pick]), np.ones((len(pick), 1)), pxy, att, D, [dict(o=0, d=0, beta=b, reach=comp.reach)],
                     block=1500, batch=16, procs=inp.procs, seed=dr['seed'], group=grp)
        return float(s['dsum'][0] / max(s['trips'][0], 1e-9))
    lo, hi = STROLL['lo'], STROLL['hi']; b = 1.0; tries = []
    for _ in range(STROLL['tries']):
        Lm = length(b); tries.append((round(b, 4), round(Lm)))
        if abs(Lm - want) < STROLL['tol'] * want: break
        if Lm > want: lo = b
        else: hi = b
        b = (lo * hi) ** 0.5
    if Lm < want and b <= STROLL['lo'] * 1.01: N.log(f'{comp.key}: the walk along the paths reaches {Lm:.0f} m at most, against {want:.0f} m')
    old = G.fastest; G.fastest = max(G.fastest, MARGIN_SPEED[comp.mode])
    try:
        L2, s2 = A.run(G, pxy[go], (att[0][go], att[1][go]), arrive[go][:, None], pxy, att, D, [dict(o=0, d=0, beta=b, reach=comp.reach)],
                       block=1500, batch=16, procs=inp.procs, label=comp.key + ' on from the paths', seed=dr['seed'], group=grp, draws=dr['k'])
    finally:
        G.fastest = old
    how['stroll'] = {'beta': round(b, 4), 'wantM': round(want, 1), 'meanM': round(float(s2['dsum'][0] / max(s2['trips'][0], 1e-9)), 1),
                     'trips': round(float(s2['trips'][0]), 1), 'lost': round(float(s2['lost'][0]), 1), 'tries': tries,
                     'paths': {'links': int(P.sum()), 'km': round(float(inp.net.length[P].sum()) / 1000, 1), 'points': int(len(pxy))}}
    on = float((np.asarray(L2[P], np.float64).sum((1, 2)) * inp.net.length[P]).sum()) / max(float(s2['dsum'][0]), 1e-9)
    how['stroll']['onPaths'] = round(on, 3)
    N.log(f"{comp.key}: walk to the paths {approach:.0f} m, on from them {how['stroll']['meanM']:.0f} m (decay {b:.3f}/km, {on:.0%} of it on the paths), against the survey's {target:.0f} m")
    return L2, s2, how


def band_km(inp, comps, loads, infos):
    """Kilometres each component lays on the network in each band (people times the length of each link, both ways), at
    scale one: (bands, fitted components) and (bands,) for the held ones together."""
    Lk = inp.net.length.astype(np.float64) / 1000
    fitted = [c for c in comps if not c.fixed]
    K = np.zeros((len(BAND_KEYS), len(fitted))); Kh = np.zeros(len(BAND_KEYS))
    for c in comps:
        L = loads[c.key]; info = infos[c.key]
        if c.kind == 'stops':
            k = np.array([sum(float((np.asarray(L[:, :, info['columns'].index(f'{b}.{w}')], np.float64).sum(1) * Lk).sum()) for w in ('alight', 'board')) for b in BAND_KEYS])
        else:
            base = float((np.asarray(L[:, :, 0], np.float64).sum(1) * Lk).sum())
            k = np.array([base * c.band_share(b) for b in BAND_KEYS])
        if c.fixed: Kh += k
        else: K[:, fitted.index(c)] = k
    return K, Kh
