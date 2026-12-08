"""Two bakes of the same inputs write meta.json's tile lists and shapes.json's bus routes in the same order. The pool lists
tiles as they finish, and a bus shape several routes share gives them in the order of a set, which Python's string hashing
changes from run to run (PYTHONHASHSEED). Runs codec.py and shapes.py as the bake does, on made-up inputs. Needs numpy,
shapely and scipy (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import csv, gzip, io, json, os, pickle, subprocess, sys, tempfile, unittest, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); BAKE = os.path.join(HERE, '..'); sys.path.insert(0, BAKE)
try:
    import numpy as np
    import shapely  # noqa: F401
    import scipy  # noqa: F401
except ImportError:   # the standard library's Python, which tests/bake-python.test.ts may run
    np = None
SEEDS = ('1', '2', '3', '4', '5', '6', '7', '8')


def run(script, args, seed, env=None):
    e = dict(os.environ, PYTHONHASHSEED=seed, **(env or {}))
    r = subprocess.run([sys.executable, '-B', os.path.join(BAKE, script), *args], env=e, capture_output=True, text=True)
    if r.returncode: raise AssertionError(r.stderr[-2000:])


@unittest.skipIf(np is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class TileLists(unittest.TestCase):
    """codec.py, the bake's last step, writes each layer's tiles west to east and, within a column, south to north."""
    def test_two_bakes_listing_their_tiles_as_they_finished_agree(s):
        tiles = {'g': [[1, 0], [-2, 3], [0, 0], [-2, -1]], 'f': [[0, 0], [-1, 0]], 'p': [[3, 2], [3, -4], [-1, 9]]}
        rng = np.random.default_rng(7); got = []
        for _ in range(3):
            with tempfile.TemporaryDirectory() as d:
                shuffled = {k: [v[i] for i in rng.permutation(len(v))] for k, v in tiles.items()}
                json.dump(dict(gw=2, gh=2, tiles=shuffled), open(f'{d}/meta.json', 'w'))
                open(f'{d}/height.bin.gz', 'wb').write(gzip.compress(np.zeros(4, '<i2').tobytes()))
                for f in ('shore.bin.gz', 'shapes.json', 'places.json'): open(f'{d}/{f}', 'wb').write(b'{}')
                run('codec.py', [d], '1'); got.append(open(f'{d}/meta.json', 'rb').read())
        s.assertEqual(len(set(got)), 1)
        s.assertEqual(json.loads(got[0])['tiles'], {k: sorted(v) for k, v in tiles.items()})


@unittest.skipIf(np is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class BusRoutes(unittest.TestCase):
    """shapes.py on a made-up GTFS feed in a small box at Sydney's centre: six routes share one shape, two others have their
    own. Run under eight hash seeds, it writes the same bytes each time, the routes by id."""
    @classmethod
    def setUpClass(c):
        c.d = tempfile.mkdtemp(); geo_, out = f'{c.d}/geo', f'{c.d}/out'
        for p in (f'{geo_}/osm', f'{geo_}/misc', out): os.makedirs(p)
        city = json.load(open(os.path.join(BAKE, '..', '..', 'shared', 'cities', 'sydney.json')))
        lat, lon = city['center']['lat'], city['center']['lon']
        c.env = dict(CITY='sydney', BAKE_BOX=f'{lat - 0.01},{lon - 0.01},{lat + 0.01},{lon + 0.01}')
        r = subprocess.run([sys.executable, '-B', '-c', 'import geo; print(geo.GW, geo.GH)'], cwd=BAKE, env=dict(os.environ, **c.env), capture_output=True, text=True)
        gw, gh = map(int, r.stdout.split())
        open(f'{out}/height.bin.gz', 'wb').write(gzip.compress(np.zeros(gw * gh, '<i2').tobytes()))
        far = shapely.LineString([(1e6, 1e6), (1e6 + 10, 1e6)])   # a bridge far away, so the search for decks has one
        pickle.dump({'rail': [], 'road': [(far, 3, False, True, False)]}, open(f'{geo_}/osm/layers.pkl', 'wb'))
        def table(rows):
            b = io.StringIO(); w = csv.writer(b); w.writerows(rows); return b.getvalue()
        routes = [f'R{i}' for i in range(1, 9)]
        trips = [(r, 'wk', f't{r}', '0', 'S1' if i < 6 else f'S{r}') for i, r in enumerate(routes)]
        pts = [(sh, round(lat + 0.001 * k + 0.0001 * j, 6), round(lon + 0.0004 * j * (1 + k), 6), j)
               for k, sh in enumerate(['S1'] + [f'S{r}' for r in routes[6:]]) for j in range(1, 12)]
        with zipfile.ZipFile(f'{geo_}/misc/gtfs.zip', 'w') as z:
            z.writestr('routes.txt', table([('route_id', 'route_type')] + [(r, '700') for r in routes]))
            z.writestr('trips.txt', table([('route_id', 'service_id', 'trip_id', 'direction_id', 'shape_id')] + trips))
            z.writestr('shapes.txt', table([('shape_id', 'shape_pt_lat', 'shape_pt_lon', 'shape_pt_sequence')] + pts))
        json.dump([], open(f'{c.d}/shapes-in.json', 'w'))
        c.got = []
        for seed in SEEDS:
            run('shapes.py', [geo_, f'{c.d}/shapes-in.json', out], seed, c.env); c.got.append(open(f'{out}/shapes.json', 'rb').read())

    def test_the_same_bytes_under_every_hash_seed(s):
        s.assertEqual(len(set(s.got)), 1)

    def test_routes_by_id(s):
        bus = json.loads(s.got[0])['bus']
        s.assertEqual(list(bus), sorted(bus)); s.assertEqual(len(bus), 8)


if __name__ == '__main__':
    unittest.main()
