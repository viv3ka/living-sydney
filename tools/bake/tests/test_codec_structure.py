"""codec.py: a ground tile's bridges read the same before the bake packs its tiles as after. shapes.py lays trains and buses on
them before the packing; when it could read only packed tiles, a whole bake put the trains back on the water under the Harbour
Bridge (22 December 2026). Needs numpy."""
import gzip, json, os, struct, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec
except ImportError:
    np = None


def tile(secs):
    body = b''; tab = {}
    for k, a in secs.items(): b = a.tobytes(); tab[k] = [len(body), int(a.size), a.dtype.str[1:], int(a.shape[-1]) if a.ndim > 1 else 1]; body += b + b'\0' * (-len(b) % 4)
    h = json.dumps({'x': 0, 's': tab}).encode(); h += b' ' * (-len(h) % 4); return struct.pack('<4sI', b'LBT1', len(h)) + h + body


@unittest.skipIf(np is None, 'needs numpy')
class Structure(unittest.TestCase):
    def test_a_deck_reads_the_same_raw_and_packed(s):
        r = np.random.default_rng(1); p = r.integers(-32000, 32000, (90, 4)).astype('<i2')
        for t in ('<u2', '<u4'):
            i = r.integers(0, 90, 300).astype(t); b = tile({'gp': p[:7], 'sp': p, 'si': i})
            with tempfile.TemporaryDirectory() as d:
                f = d + '/0_0.bin.gz'; open(f, 'wb').write(gzip.compress(b)); s.assertEqual(codec.convert(f), 1); c = gzip.open(f).read()
            s.assertEqual(c[:4], b'LBT2')
            for q in (b, c): P, I = codec.structure(q); s.assertTrue((P == p).all()); s.assertTrue((I == i.reshape(-1, 3)).all())
    def test_a_tile_with_no_deck_has_none_and_an_unknown_one_is_an_error(s):
        s.assertIsNone(codec.structure(tile({'gp': np.zeros((3, 4), '<i2')}))); s.assertRaises(ValueError, codec.structure, b'LBT9' + b'\0' * 9)
