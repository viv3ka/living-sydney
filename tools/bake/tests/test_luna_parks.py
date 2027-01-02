"""The two Luna Parks (tools/bake/cities/sydney_luna_park.py, melbourne_luna_park.py): every ride and building stands on its
mapped place at its height, drawn without holes, and the railway clears the gate it runs through. Needs the bake's Python, and
tests the park of the city CITY names."""
import os, sys, unittest
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CITY = os.environ.get('CITY', 'sydney')
try:
    import mapbox_earcut, numpy as np, shapely
    from shapely.geometry import Point
    from cities import rides
    if CITY == 'sydney': from cities import sydney_luna_park as L
    elif CITY == 'melbourne': from cities import melbourne_luna_park as L
    else: raise ImportError
except ImportError: L = None

# name: the mapped outline it stands on (or a point east and north of the gate), and the lowest and highest its top may be above the ground
TOPS = {'sydney': {'Luna Park': ((0, 0), 26.0, 26.4), 'Crystal Palace': ('crystal_palace', 16, 17), 'Coney Island': ('coney_island', 24, 25.5), 'Big Top': ('big_top', 15, 17.5), 'Ferris Wheel': ((-47.4, 45.5), 32, 35.5), 'Volaré': ('volare', 16.5, 18.5),
                   'Tango Train': ('tango', 7, 9), 'Carousel': ((-25.2, 53), 11, 13), 'Big Dipper': ('dodgems', 24, 26), 'Wild Mouse': ('hungry_horse', 11.5, 13), 'Hair Raiser': ('hair_raiser', 39, 41.5), 'Boomerang': ('boomerang', 15, 17)},
        'melbourne': {'Luna Park': ((1, -2.5), 26, 27.5), 'The Great Scenic Railway': ('wall', 14.5, 16.5), 'Carousel': ('carousel', 9, 10.5), 'Luna Palace': ('luna_palace', 11, 15.5), 'Ghost Train': ('ghost_train', 5.5, 7.5), 'Scenic Railway station': ('station', 10, 12),
                      "Pharaoh's Curse": ('pharaoh', 12, 15), 'Sky Rider': ('sky_rider', 15, 18), 'Enterprise': ('enterprise', 2, 4), 'Twin Dragon': ('dragon', 8, 9.5)}}


@unittest.skipIf(L is None, "needs the bake's Python, and a city with a Luna Park")
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = L.luna_park(); k.K = L.park()

    def test_each_stands_where_it_is_mapped(s):
        for name, (where, lo, hi) in TOPS[CITY].items():
            v = np.concatenate([m[2] for m in s.all if m[0] == name]); mid = (v.min(0) + v.max(0))[:2] / 2; top = v[:, 2].max() - L.G
            if isinstance(where, str): q = s.K.way[where]; want = (q.min(0) + q.max(0)) / 2
            else: want = s.K.at(*where)
            s.assertLess(np.hypot(*(mid - want)), {'Big Dipper': 42, 'Big Top': 12, 'Boomerang': 12}.get(name, 7), name); s.assertGreater(top, lo, name); s.assertLess(top, hi, name)

    def test_solids_are_closed_and_wound_outward(s):
        for m in s.all:
            v, f = np.asarray(m[2]), np.asarray(m[3]); s.assertTrue(np.isfinite(v).all()); e = Counter(map(tuple, np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])))
            s.assertFalse([x for x in e if e[x] != 1 or e.get((x[1], x[0]), 0) != 1][:3], (m[0], m[6]))
            t = v[f] - v.mean(0); s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), 0, (m[0], m[6]))

    @unittest.skipUnless(CITY == 'melbourne', 'the railway is Melbourne\'s')
    def test_the_railway_runs_through_the_gate(s):
        W = rides.Wall(144.9767798, -37.8672451, L.FACING, L.G).moved(d=-L.BACK); out, inner = L.scenic_laps()
        for e in (-1, 1):                                                              # at each tower the track is within its pavilion's side openings, over the cornice
            u, d, z = ((out - W.O) @ a for a in (W.U, W.N, np.array([0, 0, 1.]))); i = np.argmin(np.abs(u - e * L.SPACING / 2) + 99 * (d < -12)); s.assertLess(abs(d[i]), .9); s.assertGreater(z[i], 13.85); s.assertLess(z[i], 14.4)
        d = (inner - W.O) @ W.N; u = (inner - W.O) @ W.U; i = (np.abs(u) < 7) & (d > -12); s.assertLess(d[i].max(), -1.2); s.assertLess((inner[i, 2] - L.G).max(), 4.9)      # the inner lap passes low, under its back wall

    @unittest.skipUnless(CITY == 'sydney', "Sydney's letters")
    def test_the_name_fits_between_the_towers(s):
        W = rides.Wall.between(*L.TOWERS, L.G)
        for year in (None, 1935, 1975, 1982):
            v = np.concatenate([m[2] for m in L.gate(year) if len(m) > 6 and m[5] == 16 and m[6] == (255, 106, 80)]); u = (v - W.O) @ W.U; s.assertLess(np.abs(u).max(), 4.16, year); s.assertGreater(u.max(), 3.6, year); s.assertLess(abs(u.max() + u.min()), .3, year)

    @unittest.skipUnless(CITY == 'sydney', "Sydney's letters")
    def test_the_letters_radiate_only_in_the_eighties(s):
        sign = lambda y: np.concatenate([m[2] for m in L.gate(y) if len(m) > 6 and m[5] == 16 and m[6] == (255, 106, 80)]).round(3).tolist(); now = sign(None)
        for y in (1935, 1960, 1975, 1980): s.assertEqual(sign(y), now, y)
        s.assertNotEqual(sign(1984), now)

    @unittest.skipUnless(CITY == 'sydney', "Sydney's faces")
    def test_the_first_face_is_even_and_the_second_raises_a_brow(s):
        from cities.sydney_luna_park_past import FACES, _surface
        s.assertNotIn('left', FACES[1935]); s.assertGreater(max(w for _, w in FACES[1938]['brow']), max(w for _, w in FACES[1938]['left']) + .3); s.assertLess(sum(FACES[1938]['eyes'][3:5]), .5 * sum(FACES[1935]['eyes'][3:5]))
        for y, S in FACES.items():                                                     # the cheek stands over its fold
            F = _surface({**S, 'rough': 0}); u, w = S['folds'][0][0][2]; s.assertGreater(float(F(u + .2, w + .3)), float(F(u, w)) + .1, y)

    def test_they_are_not_too_heavy(s):
        n = Counter()
        for m in s.all: n[m[0]] += len(m[3])
        s.assertLess(max(n.values()), 52000, n.most_common(3)); s.assertLess(sum(n.values()), 150000)


if __name__ == '__main__': unittest.main()
