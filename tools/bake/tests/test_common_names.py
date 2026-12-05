"""The councils' common names (tools/bake/trees/common_names.py) and how the readers take them (tree_inventory.with_common).
Standard library only: python3 -m unittest discover -s tools/bake/tests (tests/bake-python.test.ts runs it with the rest)."""
import collections, csv, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trees'))
import common_names as cn
from cities.tree_inventory import COMMON_CSV, Tree, load_common, with_common


class Compare(unittest.TestCase):
    def test_one_name(self):
        for a, b in [('Lilly Pilly', 'Lilly-pilly'), ('London Plane tree', 'London Plane'), ('Golden Raintree', 'Golden Rain Tree'),
                     ('Broad Leaf Paperbark', 'Broad-leaved Paperbark'), ('Box Brush', 'Brush Box'), ("Hills Fig", "Hill's Fig"),
                     ('Irish Stawberry Tree', 'Irish Strawberry Tree'), ('Weaping Myall', 'Weeping Myall'),
                     ('QLD Bottle Tree', 'Queensland Bottle Tree'), ('Sweet Gum', 'Sweetgum')]:
            self.assertTrue(cn.same(a, b), (a, b))

    def test_two_names(self):
        for a, b in [('NZ Christmas Bush', 'NSW Christmas Bush'), ('W.A. Golden Wattle', 'Golden Wattle'), ('Common Alder', 'Common Elder'),
                     ('Red Ironbark', 'Grey Ironbark'), ('Coastal Banksia', 'Coast Banksia'), ('Black Wattle', 'Blackwood')]:
            self.assertFalse(cn.same(a, b), (a, b))

    def test_two_in_one(self):
        self.assertEqual(cn.alternatives('Port Jackson or Rusty Fig'), ['Port Jackson Fig', 'Port Jackson', 'Rusty Fig'])
        self.assertEqual(cn.alternatives('Liquidamber or Sweet Gum'), ['Liquidamber Gum', 'Liquidamber', 'Sweet Gum'])
        self.assertEqual(cn.alternatives('Peach/Nectarine'), ['Peach', 'Nectarine'])
        self.assertEqual(cn.alternatives('Moreton Bay Fig'), [])

    def test_styled(self):
        self.assertEqual(cn.styled('LONDON PLANE'), 'London Plane')
        self.assertEqual(cn.styled('London plane'), 'London Plane')
        self.assertEqual(cn.styled('Lemon-Scented Gum'), 'Lemon-scented Gum')
        self.assertEqual(cn.styled('Bird Of Paradise'), 'Bird of Paradise')
        self.assertEqual(cn.styled("hill's weeping fig"), "Hill's Weeping Fig")

    def test_council_name(self):
        genera = {'eucalyptus', 'euonymus'}
        self.assertEqual(cn.council_name(Tree(0, 0, 'Platanus acerifolia', 'London Plane'), 'Platanus × hispanica', 'atlas', genera), 'London Plane')
        for c in ('Not Applicable', 'TBA', 'Eucalyptus leucoxylon', 'Euonomys Japonicus'):
            self.assertEqual(cn.council_name(Tree(0, 0, 'x', c), 'Euonymus japonicus', 'atlas', genera), '', c)
        # Casey's one field, a common name matched as one
        self.assertEqual(cn.council_name(Tree(0, 0, 'Kanooka'), 'Tristaniopsis laurina', 'councils pair it so (5 of 5)', genera), 'Kanooka')
        self.assertEqual(cn.council_name(Tree(0, 0, 'Tristaniopsis laurina'), 'Tristaniopsis laurina', 'atlas exactMatch', genera), '')


class Rule(unittest.TestCase):
    """judge() on counts made up for the purpose."""
    def run_judge(self, forms, now='', n='Ficus macrophylla', cv=None, bare=None, cultivars=None):
        forms = collections.Counter(forms); cv = collections.Counter(cv or {})
        ctx = dict(G=cn.Groups({n: forms}), by=collections.defaultdict(set, {f: {f'c{i}'} for i, f in enumerate(forms)}),
                   cultivars=cultivars or {}, bare=bare or {}, vocab=collections.defaultdict(set), commons={})
        return cn.judge(n, forms, cv, now, ctx, forms)

    def test_half(self):
        self.assertEqual(self.run_judge({'Moreton Bay Fig': 6, 'Figwood': 4}, 'Figwood')[0], 'Moreton Bay Fig')
        self.assertIsNone(self.run_judge({'Moreton Bay Fig': 4, 'Figwood': 3, 'Black Fig': 3})[0])
        self.assertIsNone(self.run_judge({'Moreton Bay Fig': 5, 'Figwood': 5})[0])          # a tie is no one name

    def test_bare_genus(self):
        got = self.run_judge({'Fig': 9, 'Moreton Bay Fig': 1}, bare={'Ficus': {'fig'}})
        self.assertEqual((got[0], got[3]), (None, 'a bare genus (Fig)'))
        self.assertIsNone(self.run_judge({'Jacaranda': 9}, n='Jacaranda mimosifolia')[0])

    def test_cultivar(self):
        self.assertIsNone(self.run_judge({"'Capital' Pear": 9}, n='Pyrus calleryana')[0])
        self.assertIsNone(self.run_judge({'Capital Pear': 9}, n='Pyrus calleryana', cultivars={'Pyrus': {'capital'}})[0])
        self.assertIsNone(self.run_judge({'Golden Honeylocust': 6, 'Honey Locust': 4}, n='Gleditsia triacanthos')[0])
        self.assertIsNone(self.run_judge({'Variegated Pittosporum': 9}, n='Pittosporum eugenioides')[0])

    def test_form(self):
        # one name in several forms; most councils write 'Broad-leaved Paperbark' (two here, one for the other)
        forms = {'Broad Leaf Paperbark': 30, 'Broad-leaved Paperbark': 5, 'broad-leaved paperbark': 1}
        f = collections.Counter(forms); ctx = dict(G=cn.Groups({'Melaleuca quinquenervia': f}), by={'Broad Leaf Paperbark': {'cos'}, 'Broad-leaved Paperbark': {'ge'},
                                                    'broad-leaved paperbark': {'yarra'}}, cultivars={}, bare={}, vocab={}, commons={})
        self.assertEqual(cn.judge('Melaleuca quinquenervia', f, collections.Counter(), 'Swamp Paperbark', ctx, f)[0], 'Broad-leaved Paperbark')


class Table(unittest.TestCase):
    def test_with_common(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'common-names.csv')
            with open(p, 'w', encoding='utf-8', newline='') as f:
                w = csv.writer(f); w.writerow(cn.COLUMNS)
                w.writerow(['sydney', 'Tristaniopsis laurina', 'Water Gum', 'Kanooka', 1926, 1917, '1.00', 'sydney'])
            nm = [('Tristaniopsis laurina', 'Kanooka', 'species'), ('Tristaniopsis', 'Water Gum', 'genus'), ('', '', '')]
            self.assertEqual(with_common(nm, 'sydney', p), [('Tristaniopsis laurina', 'Water Gum', 'species'), nm[1], nm[2]])
            self.assertEqual(with_common(nm, 'melbourne', p), nm)

    def test_decided(self):
        """The names the rule was decided on (5 December 2026), as common-names.csv gives them; a species it leaves out keeps
        names.csv's name."""
        if not os.path.exists(COMMON_CSV): self.skipTest('common-names.csv not written yet')
        s, m = load_common('sydney'), load_common('melbourne')
        for city, name, want in [(s, 'Ficus macrophylla', 'Moreton Bay Fig'), (s, 'Ficus microcarpa', "Hill's Fig"),
                                 (m, 'Eucalyptus camaldulensis', 'River Red Gum'), (s, 'Melaleuca quinquenervia', 'Broad-leaved Paperbark'),
                                 (s, 'Tristaniopsis laurina', 'Water Gum'), (s, 'Platanus orientalis', 'Oriental Plane'),
                                 (m, 'Melaleuca styphelioides', 'Prickly Paperbark'), (m, 'Eucalyptus viminalis', 'Manna Gum')]:
            self.assertEqual(city.get(name), want, name)
        for city, name in [(m, 'Tristaniopsis laurina'), (m, 'Acacia melanoxylon'), (s, 'Jacaranda mimosifolia'), (m, 'Eucalyptus')]:
            self.assertNotIn(name, city)

    def test_edited(self):
        """A species whose common name was edited by hand in names.csv is kept out of the table, in both cities, so names.csv's
        name stands (the edits of 5 December 2026)."""
        if not os.path.exists(COMMON_CSV): self.skipTest('common-names.csv not written yet')
        s, m = load_common('sydney'), load_common('melbourne')
        for name in ('Brachychiton acerifolius', 'Pistacia chinensis', 'Buckinghamia celsissima', 'Prunus lusitanica', 'Quercus lusitanica',
                     'Acer platanoides', 'Strelitzia nicolai', 'Photinia glabra', 'Citrus × aurantium', 'Ficus platypoda', 'Tipuana tipu',
                     'Magnolia liliiflora', 'Grevillea longistyla', 'Acacia hamiltoniana'):
            self.assertNotIn(name, s, name); self.assertNotIn(name, m, name)
        names = {}
        with open(os.path.join(os.path.dirname(COMMON_CSV), 'names.csv'), encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                if r['how'].startswith('edited by hand: common name'): names.setdefault(r['name'], set()).add(r['common'])
        self.assertEqual(names['Brachychiton acerifolius'], {'Illawarra Flame Tree'})
        self.assertEqual(names['Prunus lusitanica'], {'Portuguese Laurel'})
        self.assertEqual(names['Quercus lusitanica'], {'Gall Oak'})


if __name__ == '__main__':
    unittest.main()
