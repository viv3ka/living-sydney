"""The `p` tile (tools/bake/ptile.py) on its fixture (tests/fixtures/movement/, made by tools/bake/ptile_fixture.py): the tile
reads back as expected.json, which tests/movement.test.ts also reads through the page's decoder, and packing the same links again
gives the same bytes. Needs numpy (the codec does): skipped by a Python without it."""
import gzip, json, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec, ptile, ptile_fixture
except ImportError:
    ptile = None

FIX = os.path.join(HERE, '..', '..', '..', 'tests', 'fixtures', 'movement')


@unittest.skipIf(ptile is None, 'needs numpy (the bake\'s Python)')
class PTile(unittest.TestCase):
    def setUp(s):
        with open(os.path.join(FIX, 'expected.json')) as f: s.want = json.load(f)
        s.got = ptile.unpack(os.path.join(FIX, 'p', '0_0.bin.gz'))

    def test_reads_every_field_of_every_link(s):
        s.assertEqual(len(s.got), len(s.want['links']))
        for g, w in zip(s.got, s.want['links']):
            s.assertEqual(set(g), set(w), g['id'])
            for k in w: s.assertEqual(g[k], w[k], f"link {w['id']}: {k}")

    def test_covers_the_contract(s):
        L = s.got
        s.assertEqual({k['kind'] for k in L}, set(ptile.KINDS[1:]))
        s.assertEqual({k['mapped'] for k in L}, {0, 1, 2})
        s.assertEqual({k['crossing'] for k in L if k['kind'] == 'crossing'}, {'signalised', 'marked', 'unmarked'})
        s.assertEqual({n for k in L for n in k['nodes']}, {None, 'station', 'stop', 'wharf'})
        s.assertEqual({k['walkWeek']['basis'] for k in L} | {k['rideWeek']['basis'] for k in L}, set(ptile.BASES))
        for f in ('bridge', 'tunnel', 'oneway', 'lit', 'sealed', 'walk', 'ride', 'push'): s.assertEqual({k[f] for k in L}, {True, False}, f)
        s.assertEqual({k['beside']['side'] for k in L if k['beside']}, {'left', 'right'})
        top = ptile.KEY_LIMIT - 1; s.assertIn(top, {k['id'] for k in L}); s.assertIn(top, {e for k in L for e in k['ends']})
        s.assertTrue(any(k['grade'] < 0 for k in L) and any(k['grade'] >= 40 for k in L))
        # the graph joins: a node key at the end of one link starts another
        s.assertTrue({k['ends'][1] for k in L} & {k['ends'][0] for k in L})

    def test_holds_each_link_in_the_tile_of_its_midpoint(s):
        for k in s.got:
            s.assertEqual(ptile.tile_of(k['line']), (0, 0), k['id'])
            s.assertLessEqual(k['line'][-1][3], ptile.MAX_LENGTH)
        s.assertTrue(any(p[0] > 1000 for k in s.got for p in k['line']))   # one runs on into the next tile

    def test_packs_the_same_bytes_again(s):
        # the tile inside the gzip: gzip's header names the system that wrote it, which differs between Pythons
        def raw(f):
            with open(f, 'rb') as g: return gzip.decompress(g.read())
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, ptile_fixture.LINKS)
            s.assertEqual(raw(os.path.join(d, '0_0.bin.gz')), raw(os.path.join(FIX, 'p', '0_0.bin.gz')))
            # and what it reads back packs to the same bytes as well
            ptile.pack(os.path.join(d, 'again.bin'), 0, 0, s.got)
            s.assertEqual(raw(os.path.join(d, 'again.bin.gz')), raw(os.path.join(FIX, 'p', '0_0.bin.gz')))

    def test_writes_the_sections_in_the_codecs_types(s):
        h, sec = ptile.read(os.path.join(FIX, 'p', '0_0.bin.gz'))
        s.assertEqual(h, {})
        s.assertEqual({k: (a.dtype.str[1:], a.shape[1] if a.ndim > 1 else 1) for k, a in sec.items()},
                      {'v': ('i2', 4), 'n': ('u2', 1), 'd': ('u1', 8), 'e': ('u4', 2), 'u': ('u4', 1), 'w': ('u1', 4), 'r': ('u1', 4)})
        s.assertFalse({'p', 'a', 'i'} & set(sec))

    def test_volume_bytes(s):
        s.assertEqual(ptile.volume_code(0), 0); s.assertAlmostEqual(ptile.people(255), 304_000, delta=1_000)
        s.assertAlmostEqual(ptile.people(101) / ptile.people(100), 1.05, delta=0.002)
        for n in (1, 20, 400, 3000, 30000): s.assertLess(abs(ptile.people(ptile.volume_code(n)) / n - 1), 0.026 + 0.5 / n)

    def test_refuses_what_the_contract_does_not_allow(s):
        base = dict(id=1, kind='path', walk=True, mapped=2, ends=[1, 2], line=[(10, 0, -10), (20, 0, -10)])
        bad = [dict(base, kind='alley'), dict(base, mapped=3), dict(base, crossing='marked'), dict(base, kind='crossing'),
               dict(base, beside={'class': 5, 'side': 'left'}), dict(base, walk=False), dict(base, ends=[1, ptile.KEY_LIMIT]),
               dict(base, id=ptile.KEY_LIMIT), dict(base, line=[(10, 0, -10), (520, 0, -10)]), dict(base, line=[(10, 0, 10), (20, 0, 10)]),
               dict(base, line=[(10, 0, -10)]), dict(base, push=True), dict(base, walk=False, ride=True, push=True),
               dict(base, tunnel=True, covered=True), dict(base, ride=True, paid=True), dict(base, walk=False, ride=True, paid=True)]
        with s.assertRaises(ValueError, msg='an id twice in one tile'): ptile.sections(0, 0, [base, dict(base, ends=[3, 4])])
        for b in bad:
            with s.assertRaises(ValueError, msg=str(b)): ptile.sections(0, 0, [b])
        with s.assertRaises(ValueError): ptile.sections(0, 0, [])
        with s.assertRaises(ValueError): ptile.sections(0, 0, [dict(base, walkWeek=ptile_fixture.NONE), base])

    def test_covered_at_the_street(s):
        """Byte 2's bit 6 (10 December 2026): read back as `covered` where set, and only there; the byte's other fields and
        byte 1's tunnel bit are as for the same link without it, so a reader that ignores the bit sees a link at the street."""
        base = dict(id=1, kind='footpath', walk=True, ride=True, mapped=1, beside={'class': 5, 'side': 'right'}, ends=[1, 2],
                    line=[(10, 0, -10), (20, 0, -10)])
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, [dict(base, covered=True), dict(base, id=2, ends=[2, 3], line=[(20, 0, -10), (30, 0, -10)])])
            a, b = ptile.unpack(os.path.join(d, '0_0.bin.gz')); D = ptile.read(os.path.join(d, '0_0.bin.gz'))[1]['d']
        s.assertIs(a['covered'], True); s.assertFalse(a['tunnel']); s.assertNotIn('covered', b)
        s.assertEqual(int(D[0, 2]), int(D[1, 2]) | 64); s.assertEqual(D[0, 1], D[1, 1])
        s.assertEqual({k: v for k, v in a.items() if k not in ('id', 'ends', 'line', 'covered', 'grade')},
                      {k: v for k, v in b.items() if k not in ('id', 'ends', 'line', 'grade')})

    def test_inside_the_fare_gates(s):
        """Byte 2's bit 7 (11 December 2026): read back as `paid` where set, and only there; the byte's other fields, and
        byte 1, are as for the same link without it, so a reader that ignores the bit sees a walking link as before."""
        base = dict(id=1, kind='path', walk=True, mapped=2, ends=[1, 2], line=[(10, 0, -10), (20, 0, -10)])
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, [dict(base, paid=True, covered=True), dict(base, id=2, ends=[2, 3], line=[(20, 0, -10), (30, 0, -10)])])
            a, b = ptile.unpack(os.path.join(d, '0_0.bin.gz')); D = ptile.read(os.path.join(d, '0_0.bin.gz'))[1]['d']
        s.assertIs(a['paid'], True); s.assertIs(a['covered'], True); s.assertNotIn('paid', b)
        s.assertEqual(int(D[0, 2]), int(D[1, 2]) | 128 | 64); s.assertEqual(D[0, 1], D[1, 1])
        s.assertEqual({k: v for k, v in a.items() if k not in ('id', 'ends', 'line', 'covered', 'paid', 'grade')},
                      {k: v for k, v in b.items() if k not in ('id', 'ends', 'line', 'grade')})

    def test_features_section(s):
        """Section f (12 December 2026, city17): pf/0_0.bin.gz is the fixture's links with their features; read back as
        expected-f.json, each link as in the tile without f plus 'features', and packed again to the same bytes."""
        with open(os.path.join(FIX, 'expected-f.json')) as f: want = json.load(f)
        got = ptile.unpack(os.path.join(FIX, 'pf', '0_0.bin.gz'))
        s.assertEqual(got, want['links'])
        for g, plain in zip(got, s.got): s.assertEqual({k: v for k, v in g.items() if k != 'features'}, plain)
        F = [k['features'] for k in got]
        s.assertEqual({f['left'] for f in F} | {f['right'] for f in F}, set(ptile.FRONTS))
        s.assertEqual({f['surface'] for f in F}, set(ptile.SURFACES)); s.assertEqual({f['own'] for f in F}, {True, False})
        s.assertIn(None, {f['setback'] for f in F}); s.assertIn(None, {f['lanes'] for f in F}); s.assertIn(None, {f['speed'] for f in F})
        h, sec = ptile.read(os.path.join(FIX, 'pf', '0_0.bin.gz')); s.assertEqual((sec['f'].dtype.str[1:], sec['f'].shape), ('u1', (len(got), 4)))
        def raw(f):
            with open(f, 'rb') as g: return gzip.decompress(g.read())
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, ptile_fixture.LINKS_F)
            s.assertEqual(raw(os.path.join(d, '0_0.bin.gz')), raw(os.path.join(FIX, 'pf', '0_0.bin.gz')))
            ptile.pack(os.path.join(d, 'again.bin'), 0, 0, got)
            s.assertEqual(raw(os.path.join(d, 'again.bin.gz')), raw(os.path.join(FIX, 'pf', '0_0.bin.gz')))

    def test_features_bytes(s):
        """Each feature round-trips through its byte to its step (half metres, fifteenths); out of range is refused, and a
        tile holds the features of every link or of none."""
        f = dict(setback=3.26, road=2, speed=60, lanes=4, left='green', right='shops', surface='gravel', canopy=0.41, own=True)
        b = ptile._features(f); back = ptile.features_of(b)
        s.assertEqual(back, dict(f, setback=3.5, canopy=6 / 15))
        s.assertEqual(ptile.features_of(ptile._features(dict(f, setback=None, road=None, speed=None, lanes=None)))['setback'], None)
        s.assertEqual(ptile._features(dict(f, setback=500.0))[0], 255)
        for bad in (dict(f, speed=55), dict(f, left='car park'), dict(f, canopy=1.2), dict(f, lanes=9), dict(f, road=15), dict(f, surface='tar'), dict(f, setback=-1)):
            with s.assertRaises(ValueError, msg=str(bad)): ptile._features(bad)
        base = dict(id=1, kind='path', walk=True, mapped=2, ends=[1, 2], line=[(10, 0, -10), (20, 0, -10)])
        with s.assertRaises(ValueError): ptile.sections(0, 0, [dict(base, features=f), dict(base, id=2, ends=[2, 3])])

    def test_one_node_is_one_key_at_one_point(s):
        """Every key the fixture shares between link ends is one point; the same key somewhere else is another node."""
        L = ptile.unpack(os.path.join(FIX, 'p', '0_0.bin.gz')); ends = [(l, e) for l in L for e in (0, 1)]; shared = 0
        for i, (a, ea) in enumerate(ends):
            for b, eb in ends[i + 1:]:
                if a['ends'][ea] == b['ends'][eb]: s.assertTrue(ptile.same_node(a, ea, b, eb), (a['id'], b['id'])); shared += 1
        s.assertGreater(shared, 5)
        bridge = next(l for l in L if l['bridge']); path = next(l for l in L if l['ends'][1] == bridge['ends'][0])
        s.assertTrue(ptile.same_node(path, 1, bridge, 0))
        below = dict(bridge, line=[[p[0], p[1] - 4.5, p[2], p[3]] for p in bridge['line']])
        s.assertFalse(ptile.same_node(path, 1, below, 0), 'the same key under the deck is another node')

    def test_codec_cannot_carry_a_32_bit_key(s):
        """Why KEY_LIMIT is 2**31: the codec's deltas for a uint32 section lose a jump of 2**31 or more. If the codec changes so
        that this fails, raise KEY_LIMIT to 2**32 and say so in the contract."""
        a = np.array([5, 4_000_000_000, 3], '<u4')
        with tempfile.TemporaryDirectory() as d:
            codec.write(os.path.join(d, 'x'), {}, {'u': a}); back = ptile.read(os.path.join(d, 'x.gz'))[1]['u']
        s.assertNotEqual(back.tolist(), a.tolist())
        b = np.array([5, ptile.KEY_LIMIT - 1, 0, ptile.KEY_LIMIT - 1], '<u4')
        with tempfile.TemporaryDirectory() as d:
            codec.write(os.path.join(d, 'x'), {}, {'u': b}); s.assertEqual(ptile.read(os.path.join(d, 'x.gz'))[1]['u'].tolist(), b.tolist())


if __name__ == '__main__': unittest.main()
