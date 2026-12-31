"""Melbourne's bridges: closed models, decks and approaches that agree with them, and what the bake lays on an approach.
It needs the bake's Python and Melbourne's frame, so it runs by itself:
CITY=melbourne .geo/venv/bin/python -m unittest tools/bake/tests/test_melbourne_bridges.py"""
import os, sys, ast, types, unittest
if os.environ.get('CITY') != 'melbourne': raise unittest.SkipTest("Melbourne's bridges stand in Melbourne's frame: run with CITY=melbourne")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np, shapely, scipy, mapbox_earcut  # noqa: F401
except ImportError: raise unittest.SkipTest("needs the bake's Python (.geo/venv)")
from shapely.geometry import LineString, box
from cities import melbourne_bridges as M
from cities.melbourne_bridges import PRINCES, SANDRIDGE, QUEENS
from conform import conform


def solids(v, f):
    """The faces of each solid in a mesh, by the corners they share."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    g = coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 0]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v)))
    c = connected_components(g, directed=False)[1][f[:, 0]]; o = np.argsort(c, kind='stable'); return np.split(f[o], np.flatnonzero(np.diff(c[o])) + 1)


def test_models_are_finite_wound_outward_and_light():
    total = 0
    for fn in M.MODELS:
        for name, kind, v, f, *_ in fn():
            v = np.asarray(v, 'f8'); f = np.asarray(f).reshape(-1, 3); total += len(f)
            assert np.isfinite(v).all() and kind == 'Bridge', name
            for s in solids(v, f):
                t = v[s] - v[s].reshape(-1, 3).mean(0); assert np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > -1e-6, name
    assert total < 120_000


def test_no_face_reaches_past_what_its_tile_can_store():
    # a tile's corners are 16-bit sixteenths of a metre from its middle: 2047.9 m, so 47.9 m past the edge of a 4 km far tile
    import lod
    for fn in M.MODELS:
        for name, _, v, f, *_ in fn():
            for lv, m in {'near': (v, f), **lod.levels(v, f)}.items():
                if m is None or not len(m[1]): continue
                p = np.asarray(m[0], 'f8')[np.asarray(m[1]).reshape(-1, 3)][:, :, :2]; c = (np.floor(np.floor(p.mean(1) / 1000) / 4) * 4000 + 2000)[:, None]
                assert np.abs(p - c).max() < 2047, (name, lv)


def test_decks_clear_the_water_and_stay_under_the_surveyed_tops():
    tops = {'Princes Bridge': 11.5, 'Queens Bridge': 5.5, 'Sandridge Bridge': 7.0, 'Evan Walker Bridge': 7.0, 'Seafarers Bridge': 14.5, 'Morell Bridge': 9.0}
    for B in M.BRIDGES: z = B.deck(np.linspace(0, B.len, 50)); assert z.min() > 1.5 and z.max() < tops[B.name], B.name


def test_a_line_over_is_carried_and_one_under_is_not():
    for B in M.BRIDGES:
        if B is M.EVAN: continue
        assert M.carried(B.xy(np.linspace(0, B.len, 20), 0.)) is B, B.name
        assert M.carried(B.xy(np.full(20, B.len / 2), np.linspace(-40, 40, 20))) is None, B.name
    assert M.carried(np.array(M.WEBB_LINE)) == 'webb' and M.carried(np.array([[0., 0], [100, 0]])) is None


def test_deck_level_is_the_models():
    p = PRINCES.xy(np.linspace(-20, PRINCES.len + 20, 40), 3.); z = M.deck_level(None, 2, p, np.zeros(40), np.full(40, 9.2)); q = np.linspace(-20, PRINCES.len + 20, 40)
    k = (q >= 0) & (q <= PRINCES.len); assert np.allclose(z[k], PRINCES.deck(q[k])) and (z[~k] >= 9.2).all()


def bake_functions(ground=4.0):
    """The bake's own ribbon and lay_line: bake.py is a script that needs its inputs, so its functions are taken from its text."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake.py'); want = {'Mesh', 'ribbon', 'clip_lines', 'lay_line'}
    ns = dict(np=np, shapely=shapely, math=__import__('math'), LineString=LineString, conform=conform, decks=__import__('decks'), Q=16, CELL=31.25, GX0=-32000, GN0=-39000, MAT={'deckside': 99}, FINE=None, height=lambda x, n: np.full(np.shape(x), ground))
    t = ast.parse(open(path).read()); exec(compile(ast.Module([n for n in t.body if getattr(n, 'name', '') in want], []), path, 'exec'), ns); return types.SimpleNamespace(**ns)


def test_an_approach_lifts_the_road_and_leaves_the_path_beneath():
    b = bake_functions(); bx = box(0, -1000, 1000, 0); ap = [(*a, [b.Mesh() for _ in range(4)]) for a in M.approaches()[:2]]
    road = PRINCES.xy(np.linspace(-80, 0, 9), 0.); under = PRINCES.xy(np.full(9, -8.), np.linspace(-60, 60, 9)); ov = b.Mesh()
    b.lay_line(ov, ap, bx, road, 12, 5, lay=2); n = ov.n; b.lay_line(ov, ap, bx, under, 4, 8, lay=1)
    ms = ap[0][3]; assert n and ms[2].n and not ms[1].n and ov.n > n              # part of the road up, none of the path
    ms[2].lay(31.25, lambda x, k: ap[0][2](x, k, b.height(x, k))); v = np.concatenate(ms[2].v); q = PRINCES.local(v[:, 0], v[:, 1]); q = q[0] - PRINCES.skew * q[1]
    assert np.abs(v[:, 2] - PRINCES.deck(q)).max() < .08
    assert np.isclose(np.hypot(*np.diff(road, axis=0).T).sum(), 80) and v[:, 3].max() > 300      # its lines carry on along it (quarter metres)


def test_walkers_climb_the_approach():
    import paths
    paths.S = dict(HG=np.full((2081, 2273), 4., 'f4'), CELL=31.25, GX0=-32000, GN0=-39000, APPROACHES=M.approaches())
    try:
        up = paths.on_ground(PRINCES.xy(np.linspace(-30, 0, 10), 8.)); assert np.allclose(up, PRINCES.deck(np.linspace(-30, 0, 10)), atol=.07)
        assert (paths.on_ground(PRINCES.xy(np.full(10, -8.), np.linspace(-50, 50, 10))) == 4).all()
    finally: paths.S = None


def load_tests(loader, tests, pattern): return unittest.TestSuite(unittest.FunctionTestCase(f) for k, f in sorted(globals().items()) if k.startswith('test_'))


if __name__ == '__main__': unittest.main()
