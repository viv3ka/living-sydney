"""Sydney's council tree reader, on features in the City of Sydney layer's own shape (taken from the layer as fetched on
5 December 2026), and the names it relies on. Standard library only: python3 -m unittest discover -s tools/bake/tests
(tests/bake-python.test.ts runs it with the rest)."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from cities import sydney_trees as st
from cities.tree_inventory import Tree, key, load_names


def feature(lon, lat, **p):
    base = dict(TreeType='Street Tree', SpeciesName='', CommonName='', TreeHeight=None, TreeCanopyNS=None, Tree_Status='Tree',
                Tree_Age='Mature', DBH_in_cm=None)
    return dict(type='Feature', geometry=dict(type='Point', coordinates=[lon, lat]), properties=base | p)


PLANE = feature(151.194439278638, -33.8704201924934, SpeciesName='Platanus acerifolia', CommonName='London Plane', TreeHeight=14,
                TreeCanopyNS=12, DBH_in_cm=31)
GUM = feature(151.184681385069, -33.9090452161211, TreeType='Park Tree', SpeciesName='Z_Eucalyptus camaldulensis',
              CommonName='River Pepermint', TreeHeight=13, TreeCanopyNS=6, DBH_in_cm=39)
SLIP = feature(151.191918495054, -33.8925642691878, SpeciesName='Eucalyptus sideroxylon', CommonName='Ironbark', TreeHeight=812,
               TreeCanopyNS=7, DBH_in_cm=26)


class Reader(unittest.TestCase):
    def test_row(self):
        self.assertEqual(st.cos_row(PLANE), Tree(151.194439278638, -33.8704201924934, 'Platanus acerifolia', 'London Plane', h=14.0,
                                                 hhow='measured', crown=12.0, dbh=31.0))

    def test_z_prefix(self):
        t = st.cos_row(GUM)
        self.assertEqual((t.spelling, t.h, t.crown), ('Eucalyptus camaldulensis', 13.0, 6.0))

    def test_slip_is_read_as_given(self):
        # the reader keeps the council's 812 m; build() refuses it past TALLEST and the fit gives the height
        self.assertEqual(st.cos_row(SLIP).h, 812.0)
        self.assertGreater(812.0, st.TALLEST)

    def test_dropped(self):
        self.assertEqual(st.cos_row(dict(PLANE, geometry=None)), 'no position')
        self.assertEqual(st.cos_row(feature(151.2, -33.87, SpeciesName='Ficus', Tree_Status='Stump')), 'not a standing tree')

    def test_no_height(self):
        t = st.cos_row(feature(151.2, -33.87, SpeciesName='Ficus', TreeHeight=0, TreeCanopyNS=0, DBH_in_cm=0))
        self.assertEqual((t.h, t.hhow, t.crown, t.dbh), (None, '', None, None))

    def test_read_cuts_to_the_box(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump(dict(type='FeatureCollection', features=[PLANE, GUM, SLIP]), open(os.path.join(d, st.FILE), 'w'))
            trees, src, files, drops, total = st.read(d, (-33.90, 151.18, -33.86, 151.20))
        self.assertEqual([t.spelling for t in trees], ['Platanus acerifolia', 'Eucalyptus sideroxylon'])
        self.assertEqual((src, files, dict(drops['cos-trees']), total['cos-trees']), ([0, 0], [st.FILE] * 2, {'outside the map': 1}, 3))

    def test_source(self):
        self.assertEqual(st.TREE_SOURCES, [dict(id='cos-trees', name='City of Sydney', asof='2026', licence='CC BY 4.0')])
        self.assertEqual([st.HSRC.get(w, 2) for w in ('measured', 'fit', 'genus median', 'fit of all', 'median of all')], [0, 2, 2, 2, 2])

    def test_names(self):
        n = load_names()
        if not n: self.skipTest('names.csv not written yet')
        for spelling, name in [('Platanus acerifolia', 'Platanus × hispanica'), ("Waterhousea flori. 'Green Ave'", 'Syzygium floribundum'),
                               ('Michelia champaca', 'Magnolia champaca'), ('Bizmarckia nobilis', 'Bismarckia nobilis'),
                               ('Eucalyptus camaldulensis', 'Eucalyptus camaldulensis'), ('Not Required', '')]:
            self.assertEqual(n[key(spelling)][0], name, spelling)


if __name__ == '__main__':
    unittest.main()
