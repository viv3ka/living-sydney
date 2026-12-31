"""Compare a baked city with another (a pinned release's tar, or a folder) and say what changed, file by file and section by
section, to show that a rebake changed only what it was meant to.

  python tools/bake/compare_city.py release/living-melbourne-city-e7f2015ecb.tar web/public/melbourne/city [report.json]

Either side may be a tar made by tools/pack-city.sh (its members under city/) or a baked city's folder. Files are compared
byte for byte; a gzipped file whose bytes differ is compared again unzipped, since gzip records when it was written (shore.py
writes a new time on every bake), and of meta.json the keys whose values differ are named. Where a tile's bytes differ, both are decoded (LBT2, tools/bake/codec.py) and compared section by section:
a mesh (sections p, a and i, with any prefix) as a multiset of triangles, each triangle its three vertices' rows in winding
order, so that the far building tiles (l/), whose parts are assembled in the order they finish, compare equal when only
their order differs; any other section as an exact array. In tree tiles (t/) the street lights (`l`) must be unchanged;
the trees (`t`, with `k`, `q` and `c`) are summarised: how many, how many are the city's own (a source in `q`), and whether
every tree the bake placed itself in the new tile was already in the old one, and whether they are the same. Where both cities
have trees.json, each city tree is matched by place with the old one and what changed in it is counted (height, crown,
hsrc, the rest of q, botanical and common name), and of trees.json the taxa whose common name or anything else changed are
named. A source that trees.json marks `kind: "aerial"` (a survey from the air) is counted apart: its trees are neither the
bake's own nor matched with the old city's trees, which are matched against the inventories' alone.

A tree whose source is a map's (`kind` "map" in trees.json's sources) is the bake's own, named by a pool (TREE_POOLS): it is
counted with the bake's own trees, not the city's. Of the bake's own trees, by place, the old and new are compared once a
pooled tree's marks are taken off (its taxon, its source, hsrc 2 and basis 1, tree_hook.Hook.pool): if what is left is the
same, a pool changed nothing else. Each pooled tree is checked for those marks.

A pool's entry may name a stratum (the tree contract, 6 December 2026): a `small` tree or a `mangrove` takes a height in its
band (tree_hook.STRATA) and never one taller than the bake drew. So the bake's own trees are also matched by place, old with
new: at each place the same taxon, q and crown once a pool's marks are off, and a height that is the same or lower; a height
that fell must be a pooled tree's, and lie in its band. With `--pools <city> <geo>`, the city's TREE_POOLS is read for each
pool entry's word, by its source and taxon: a tree may fall only if its entry is banded, and a banded tree left taller than
its band is listed. Without it, a fallen height is checked against every band at once.

  python tools/bake/compare_city.py old.tar web/public/sydney/city report.json --pools sydney .geo/sydney
"""
import collections, gzip, hashlib, importlib, io, json, os, struct, sys, tarfile
import numpy as np
import slim

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def decode(b):
    """A packed tile's header and sections as it holds them, the inverse of codec.enc and slim.write; an LBT3 tile's still want
    slim.whole, which puts back what it leaves out."""
    b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    if b[:4] not in (b'LBT2', b'LBT3'): raise ValueError('not a packed tile')
    n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); o = 8 + n; s = {}
    for k, (off, cnt, t, w) in h.pop('s').items():
        if t[0] in 'rh': s[k] = slim.unform(b, o + off, cnt, t); continue
        p = o + off; dt = np.dtype('<' + t); rows = cnt // w
        if dt.kind == 'i' and dt.itemsize == 2:
            cols = []
            for j in range(w):
                lo = np.frombuffer(b, 'u1', rows, p + j * 2 * rows).astype('i8'); hi = np.frombuffer(b, 'u1', rows, p + j * 2 * rows + rows).astype('i8')
                z = lo | (hi << 8); cols.append((np.cumsum((z >> 1) ^ -(z & 1)) & 0xffff).astype('u2').view('i2'))
            a = np.column_stack(cols) if w > 1 else cols[0]
        elif dt == np.uint8:
            a = (np.cumsum(np.frombuffer(b, 'u1', cnt, p).reshape(w, rows).astype('i8'), axis=1) & 255).astype('u1').T
            a = a.reshape(-1) if w == 1 else a
        else:
            sz = dt.itemsize; z = np.zeros(cnt, 'u8')
            for q in range(sz): z |= np.frombuffer(b, 'u1', cnt, p + q * cnt).astype('u8') << np.uint64(8 * q)
            d = (z >> np.uint64(1)).astype('i8') ^ -(z & np.uint64(1)).astype('i8')
            a = (np.cumsum(d) & ((1 << (8 * sz)) - 1)).astype('u' + str(sz)).view(dt) if sz < 8 else np.cumsum(d).view(dt)
            a = a.reshape(-1, w) if w > 1 else a
        s[k] = a
    return h, s


def content(b, n, L):
    """The header and sections of tile n (its name in the city), all put back that slim.py leaves out; L is its city's height grid."""
    k, xy = n.split('/'); return slim.whole(*decode(b), L, k, *(int(v) for v in xy.split('.')[0].split('_')))


def triangles(s, pre):
    """The multiset of a mesh's triangles: each its three vertices (position and attribute rows, as bytes) in winding order,
    started from the least, so that a triangle compares equal wherever it sits in the buffers. One with two corners alike covers
    nothing and is not counted (weld.py leaves such out)."""
    p, a, i = s[pre + 'p'], s.get(pre + 'a'), s[pre + 'i']
    p = p.reshape(len(p), -1); a = a.reshape(len(p), -1) if a is not None else np.zeros((len(p), 0), 'u1')
    v = [p[j].tobytes() + a[j].tobytes() for j in range(len(p))]
    out = collections.Counter()
    for t in np.asarray(i, 'i8').reshape(-1, 3):
        r = [v[t[0]], v[t[1]], v[t[2]]]
        if len(set(r)) < 3: continue
        m = r.index(min(r)); out[tuple(r[m:] + r[:m])] += 1
    return out


def same_tile(a, b, n='b/0_0', lands=(None, None)):
    """'' when two tiles hold the same content, else what differs."""
    (ha, sa), (hb, sb) = content(a, n, lands[0]), content(b, n, lands[1])
    if ha != hb: return 'header'
    if set(sa) != set(sb): return f'sections {sorted(sa)} and {sorted(sb)}'
    meshes = {k[:-1] for k in sa if k.endswith('i') and k[:-1] + 'p' in sa}
    for pre in sorted(meshes):
        if triangles(sa, pre) != triangles(sb, pre): return f'mesh {pre or "(none)"}'
    for k in sa:
        if k[:-1] in meshes and k[-1] in 'pai': continue
        if sa[k].shape != sb[k].shape or not np.array_equal(sa[k], sb[k]): return f'section {k}'
    return ''


POOL_MARKS = 1023 | (3 << 10) | (3 << 12)   # q's source, hsrc and basis: what a pool sets on one of the bake's own trees
from tree_hook import STRATA   # the bands a pool's stratum gives, in metres (the hook needs only numpy, as this does)


def kinds(q, air=(), maps=()):
    """Each tree's kind by its source in `q` (bits 0-9): the inventories' (a source neither from the air nor a map's), from
    the air (a source in air), and the bake's own (no source, or a map's: a pool named it). Three boolean arrays."""
    src = q & 1023; aer = np.isin(src, list(air)); pooled = np.isin(src, list(maps))
    return (src > 0) & ~aer & ~pooled, aer, (src == 0) | pooled


def city_trees(s, taxa, air=(), maps=()):
    """A tile's city trees (a source in `q`, not one in air or maps) by place: (east, ground, south) -> [(height dm, crown,
    hsrc, the rest of q, botanical name, common name)], the names through trees.json's taxa."""
    t = s.get('t', np.zeros((0, 4), 'i2')).reshape(-1, 4); q = s.get('q', np.zeros(len(t), 'u2')).astype('i8')
    k = s.get('k', np.zeros(len(t), 'u2')); c = s.get('c', np.zeros(len(t), 'u1')); out = collections.defaultdict(list)
    for j in np.flatnonzero(kinds(q, air, maps)[0]):
        x = taxa[int(k[j])] if int(k[j]) < len(taxa) else {}
        out[(int(t[j, 0]), int(t[j, 1]), int(t[j, 2]))].append((int(t[j, 3]), int(c[j]), int(q[j] >> 10 & 3), int(q[j] & ~(3 << 10)), x.get('n'), x.get('c')))
    return out


def placed_rows(s, t, keep, maps=()):
    """The bake's own trees of a tile, each (place and height, taxon, q, crown) with a pool's marks taken off, as a multiset."""
    q = s.get('q', np.zeros(len(t), 'u2')).astype('i8'); k = s.get('k', np.zeros(len(t), 'u2')).astype('i8')
    c = s.get('c', np.zeros(len(t), 'u1')).astype('i8'); pooled = np.isin(q & 1023, list(maps))
    k = np.where(pooled, 0, k); q = np.where(pooled, q & ~POOL_MARKS, q)
    return collections.Counter((bytes(t[j]), int(k[j]), int(q[j]), int(c[j])) for j in np.flatnonzero(keep))


def own_heights(sa, ta, keep_a, sb, tb, keep_b, maps=((), ()), bands=None):
    """The bake's own trees of a tile (keep_a and keep_b of the old and new), paired by place, then by taxon, q and crown with
    a pool's marks off: whether the places are the same, and if so how many trees changed beyond a pool's marks, were named
    anew by a pool already there, rose, or fell; and of those that fell, how many may not (not pooled, their entry not
    banded, or below or above its band). `bands` is pool_bands()'s {(source, taxon): (word, lowest, highest)} for the new
    city, heights in decimetres; None checks a fallen height against every band of tree_hook.STRATA at once."""
    def rows(s, t, keep, m):
        q = s.get('q', np.zeros(len(t), 'u2')).astype('i8')[keep]; k = s.get('k', np.zeros(len(t), 'u2')).astype('i8')[keep]
        c = s.get('c', np.zeros(len(t), 'u1')).astype('i8')[keep]; t = t[keep].astype('i8'); pooled = np.isin(q & 1023, list(m))
        ko = np.where(pooled, 0, k); qo = np.where(pooled, q & ~POOL_MARKS, q)
        place = ((t[:, 0] & 0xffff) << 32) | ((t[:, 1] & 0xffff) << 16) | (t[:, 2] & 0xffff)
        o = np.lexsort((t[:, 3], c, qo, ko, place))
        return place[o], t[o, 3], k[o], q[o], c[o], ko[o], qo[o], pooled[o]
    pa, ha, ka, qa, ca, koa, qoa, pla = rows(sa, ta, keep_a, maps[0])
    pb, hb, kb, qb, cb, kob, qob, plb = rows(sb, tb, keep_b, maps[1])
    r = dict(own_places_same=bool(len(pa) == len(pb) and np.array_equal(pa, pb)))
    if not r['own_places_same']: return r
    dh = hb - ha; fell = dh < 0
    r.update(own_rest_changed=int(((koa != kob) | (qoa != qob) | (ca != cb)).sum()), pooled_renamed=int((pla & plb & ((ka != kb) | (qa != qb))).sum()),
             own_rose=int((dh > 0).sum()), own_fell=int(fell.sum()))
    word = np.full(len(pb), '', object); lo = np.full(len(pb), np.nan); hi = np.full(len(pb), np.nan)
    if bands is None:
        b = [v for v in STRATA.values() if v]
        if b: lo[plb], hi[plb] = min(v[0] for v in b) * 10, max(v[1] for v in b) * 10
    else:
        key = (qb & 1023) * 65536 + kb
        for u in np.unique(key[plb]):
            m = plb & (key == u); w = bands.get((int(u) // 65536, int(u) % 65536))
            word[m] = w[0] if w else 'none'
            if w and w[1] is not None: lo[m], hi[m] = w[1], w[2]
    banded = np.isfinite(lo)
    ok = plb & banded & (hb >= lo - 1) & (hb <= hi + 1)      # a decimetre either way: the height is written to the nearest
    r['own_fell_wrong'] = int((fell & ~ok).sum())
    # a band's tree the hook should have lowered: known only with the pools (without them every pooled tree is given every band)
    r['own_banded_too_tall'] = int((banded & ~fell & (hb > hi + 1)).sum()) if bands is not None else 0
    if bands is not None:
        for w in np.unique(word[plb]):
            m = plb & (word == w)
            r[f'stratum_{w}'] = int(m.sum()); r[f'stratum_{w}_fell'] = int((m & fell).sum())
            r[f'stratum_{w}_dm_old'] = int(ha[m].sum()); r[f'stratum_{w}_dm_new'] = int(hb[m].sum())
            r[f'stratum_{w}_10m_old'] = int((m & (ha >= 100)).sum()); r[f'stratum_{w}_10m_new'] = int((m & (hb >= 100)).sum())
    return r


def pool_bands(city, geo, taxa):
    """{(source in q, taxon in k): (word, lowest, highest)} for every entry of the city's pools (its TREE_POOLS, read as the
    bake reads it), the band in decimetres from tree_hook.STRATA, (word, None, None) for one with no band and ('none', None,
    None) for one with no word; `taxa` the new city's trees.json taxa, numbered as in its tiles. And how many entries took
    each word, and how many sources and taxa took two."""
    import tree_hook
    mod = tree_hook.hook_module(importlib.import_module('cities.' + city))
    b = json.load(open(os.path.join(ROOT, 'shared', 'cities', city + '.json'), encoding='utf-8'))['bounds']
    d = mod.TREE_POOLS(geo, (b['south'], b['west'], b['north'], b['east']))
    k_of = {x.get('n'): j for j, x in enumerate(taxa) if x and x.get('n')}
    out, words, two = {}, collections.Counter(), 0
    for p in d['pools'][1:]:
        if not p: continue
        for t in p['taxa']:
            w = (t[3] if len(t) > 3 else None) or 'none'; band = STRATA.get(w)
            v = (w, band[0] * 10, band[1] * 10) if band else (w, None, None); key = (p['src'] + 1, k_of.get(str(t[0]).strip()))
            words[w] += 1
            if key in out and out[key] != v: two += 1
            out.setdefault(key, v)
    return out, dict(words=dict(words), sources_and_taxa_with_two_words=two, bands={w: v for w, v in STRATA.items()})


def tree_tile(a, b, taxa=(None, None), air=((), ()), maps=((), ()), bands=None, n='t/0_0', lands=(None, None)):
    """What changed in one tree tile (old a, new b; either may be None). With both cities' trees.json taxa, the city trees are
    matched by place and what changed in each is counted: height, crown, hsrc, the rest of q, botanical and common name. air
    holds each city's sources from the air (their numbers in q), whose trees are counted apart and not matched; maps each
    city's sources of kind "map", whose trees are the bake's own, named by a pool; bands the new city's pool entries' bands
    (pool_bands()), or None."""
    sa = content(a, n, lands[0])[1] if a else {}; sb = content(b, n, lands[1])[1] if b else {}
    la, lb = sa.get('l'), sb.get('l')
    lights = (la is None and lb is None) or (la is not None and lb is not None and np.array_equal(la, lb))
    ta = sa.get('t', np.zeros((0, 4), 'i2')).reshape(-1, 4); tb = sb.get('t', np.zeros((0, 4), 'i2')).reshape(-1, 4)
    q = sb.get('q', np.zeros(len(tb), 'u2')).astype('i8')   # bits 0-9 source, 10-11 hsrc, 12-13 basis (tree_hook.py)
    own, aer, bake = kinds(q, air[1], maps[1])
    # by place (east, ground, south): a pool's small tree or mangrove may stand lower than it stood
    old = collections.Counter(map(bytes, np.ascontiguousarray(ta[:, :3]))); placed = collections.Counter(map(bytes, np.ascontiguousarray(tb[bake][:, :3])))
    hs = (q[own] >> 10) & 3
    qa = sa.get('q', np.zeros(len(ta), 'u2')).astype('i8'); _, aer_old, bake_old = kinds(qa, air[0], maps[0])
    placed_old = collections.Counter(map(bytes, ta[bake_old])); placed_now = collections.Counter(map(bytes, tb[bake]))
    # the bake's own named by a pool: its taxon, a map's source, hsrc 2 (its height the bake's) and basis 1 (estimated)
    pooled = np.isin(q & 1023, list(maps[1])); kb = sb.get('k', np.zeros(len(tb), 'u2')).astype('i8')
    pool_ok = pooled & (kb > 0) & (((q >> 10) & 3) == 2) & (((q >> 12) & 3) == 1)
    r = dict(lights_same=lights, old=len(ta), new=len(tb), city=int(own.sum()), placed=int(bake.sum()),
             aerial=int(aer.sum()), aerial_old=int(aer_old.sum()), placed_old=int(bake_old.sum()),
             placed_were_there=not (placed - old), placed_same=placed_now == placed_old, dropped=sum((old - placed).values()),
             pooled=int(pooled.sum()), pooled_marked_wrong=int((pooled & ~pool_ok).sum()),
             placed_same_but_pools=placed_rows(sa, ta, bake_old, maps[0]) == placed_rows(sb, tb, bake, maps[1]),
             city_hsrc0=int((hs == 0).sum()), city_hsrc1=int((hs == 1).sum()), city_hsrc2=int((hs == 2).sum()),
             over=int(len(tb) >= 5200))
    r.update(own_heights(sa, ta, bake_old, sb, tb, bake, maps, bands))
    if pooled.any():
        for n, m in zip(*np.unique(q[pooled] & 1023, return_counts=True)): r[f'pooled_src_{int(n)}'] = int(m)
    if taxa[0] is not None:
        ca, cb = city_trees(sa, taxa[0], air[0], maps[0]), city_trees(sb, taxa[1], air[1], maps[1]); ch = collections.Counter()
        for p in set(ca) | set(cb):
            by = lambda u: (str(u[4]), u[3], u[0], u[1], u[2])   # trees sharing a place paired by name first, then the rest
            x, y = sorted(ca.get(p, []), key=by), sorted(cb.get(p, []), key=by)
            if len(x) != len(y): ch['city_unmatched'] += abs(len(x) - len(y)); continue
            for u, v in zip(x, y):
                d = [f for f, i in (('height', 0), ('crown', 1), ('hsrc', 2), ('q_rest', 3), ('botanical', 4), ('common', 5)) if u[i] != v[i]]
                ch['city_matched'] += 1
                if d: ch['city_changed'] += 1
                for f in d: ch['city_' + f] += 1
                if 'hsrc' in d: ch[f'city_hsrc_{u[2]}_to_{v[2]}'] += 1
                if 'crown' in d: ch['city_crown_dropped' if v[1] == 0 else 'city_crown_gained' if u[1] == 0 else 'city_crown_other'] += 1
        r.update(ch)
    return r


def files(src):
    """name -> bytes getter, for a pack-city tar (names under city/) or a baked city's folder."""
    if os.path.isdir(src):
        out = {}
        for d, _, fs in os.walk(src):
            for f in fs:
                path = os.path.join(d, f); out[os.path.relpath(path, src)] = (lambda path=path: open(path, 'rb').read())
        return out
    tf = tarfile.open(src); out = {}
    for m in tf.getmembers():
        if m.isfile() and m.name.startswith('city/'): out[m.name[5:]] = (lambda m=m: tf.extractfile(m).read())
    return out


def main(old_src, new_src, report=None, pools=None):
    A, B = files(old_src), files(new_src)
    names = sorted(set(A) | set(B)); out = collections.defaultdict(list); trees = collections.Counter(); notes = []
    tj = [json.loads(X['trees.json']()) if 'trees.json' in X else None for X in (A, B)]
    taxa = tuple([x or {} for x in t['taxa']] if t and 'taxa' in t else None for t in tj)   # index 0 is null: no taxon
    air, maps = (tuple(frozenset(i for i, x in enumerate(t.get('sources') or []) if x and x.get('kind') == kind) if t else frozenset() for t in tj)
                 for kind in ('aerial', 'map'))
    if taxa[0] is not None and taxa[1] is not None:
        na, nb = {x.get('n'): x for x in taxa[0]}, {x.get('n'): x for x in taxa[1]}
        notes.append({'trees.json taxa': dict(old=len(taxa[0]), new=len(taxa[1]), same_order=[x.get('n') for x in taxa[0]] == [x.get('n') for x in taxa[1]],
                                              old_first_in_new=taxa[1][:len(taxa[0])] == taxa[0],
                                              common_changed=sorted(f"{n}: {na[n].get('c')!r} -> {nb[n].get('c')!r}" for n in set(na) & set(nb) if na[n].get('c') != nb[n].get('c')),
                                              # the trait key alone (the trait table gave the taxon a row of its own), and anything else
                                              key_changed=sorted(f"{n}: {na[n].get('k')!r} -> {nb[n].get('k')!r}" for n in set(na) & set(nb) if na[n].get('k') != nb[n].get('k')),
                                              other_changed=sorted(n for n in set(na) & set(nb) if {k: v for k, v in na[n].items() if k not in ('c', 'k')} != {k: v for k, v in nb[n].items() if k not in ('c', 'k')}),
                                              old_first_in_new_by_name=[x.get('n') for x in taxa[1][:len(taxa[0])]] == [x.get('n') for x in taxa[0]],
                                              only_old=sorted(set(na) - set(nb)), only_new=sorted(set(nb) - set(na))),
                      'trees.json keys that differ': sorted(k for k in set(tj[0]) | set(tj[1]) if tj[0].get(k) != tj[1].get(k)),
                      'trees.json sources': dict(old=len(tj[0].get('sources') or []), new=len(tj[1].get('sources') or []),
                                                 old_first_in_new=(tj[1].get('sources') or [])[:len(tj[0].get('sources') or [])] == (tj[0].get('sources') or []),
                                                 aerial=len(air[1]), maps=len(maps[1]))})
    bands = None
    if pools and taxa[1] is not None:
        bands, about = pool_bands(pools[0], pools[1], taxa[1]); notes.append({'pool entries': about})
    lands = tuple(slim.Land(json.loads(X['meta.json']()), gzip.decompress(X['height.bin.gz']())) if 'meta.json' in X and 'height.bin.gz' in X else None for X in (A, B))
    for n in names:
        a = A[n]() if n in A else None; b = B[n]() if n in B else None
        top = n.split('/')[0] if '/' in n else n
        if n.startswith('t/'):
            r = tree_tile(a, b, taxa, air, maps, bands, n, lands)
            if not r['lights_same']: out['t: street lights changed'].append(n)
            # the same places, and no height risen, none fallen but into a pool entry's band, none of a band left above it
            lowered = r.get('own_places_same') and not (r.get('own_rose') or r.get('own_fell_wrong') or r.get('own_banded_too_tall'))
            if not r['placed_same'] and not lowered: out["t: the bake's own trees changed"].append(n)
            if not r['placed_same'] and lowered: out["t: the bake's own trees changed only by pooled trees lowered into their band"].append(n)
            if r.get('own_banded_too_tall'): out["t: a pooled tree of a banded stratum left taller than its band"].append(n)
            # where the bake's own stand where they stood: did anything but a pool's marks and band change (a moved tree is listed above)
            if (r['placed_same'] and not r['placed_same_but_pools']) or r.get('own_rest_changed'):
                out["t: the bake's own trees changed beyond a pool's taxon, source and basis"].append(n)
            if r['pooled_marked_wrong']: out["t: a pooled tree without a taxon, hsrc 2 or basis 1"].append(n)
            if r['pooled']: out['t: with pooled trees'].append(n)
            if not r['placed_were_there']: out['t: a placed tree that was not there before'].append(n)
            trees.update(tiles=1, **{k: v for k, v in r.items() if not isinstance(v, bool)})
            if r['over']: out['t: at the cap'].append(n)
            out['t: same bytes' if a == b else 't: changed' if a and b else 't: new' if b else 't: gone'].append(n)
            continue
        if a == b: out[f'{top}: same bytes'].append(n); continue
        if a is None or b is None: out[f'{top}: only in the {"new" if a is None else "old"}'].append(n); continue
        if n == 'meta.json':
            ma, mb = json.loads(a), json.loads(b)
            keys = sorted(k for k in set(ma) | set(mb) if k != 'tiles' and ma.get(k) != mb.get(k))
            ta, tb = ({k: {tuple(x) for x in v} for k, v in m.get('tiles', {}).items()} for m in (ma, mb))   # listed as they finish
            tiles = {k: dict(added=len(tb.get(k, set()) - ta.get(k, set())), gone=len(ta.get(k, set()) - tb.get(k, set())))
                     for k in sorted(set(ta) | set(tb)) if ta.get(k) != tb.get(k)}
            notes.append({'meta.json keys that differ': keys, 'meta.json tile lists that differ': tiles})
        if n.endswith('.gz') and top in 'gfbml' and len(top) == 1:
            why = same_tile(a, b, n, lands)
            out[f'{top}: same content, other order' if not why else f'{top}: different ({why.split()[0]})'].append(n)
            continue
        if n.endswith('.gz') and gzip.decompress(a) == gzip.decompress(b):
            out[f'{top}: same content, other gzip header'].append(n); continue   # gzip keeps the time it was written
        if n.endswith(('.json', '.json.gz')) and n not in ('meta.json', 'meta.json.gz', 'trees.json', 'trees.json.gz'):
            ja, jb = (json.loads(gzip.decompress(x) if n.endswith('.gz') else x) for x in (a, b))
            if ja == jb: out[f'{top}: same content, keys in another order'].append(n); continue   # shapes.py gathers routes in a set
        out[f'{top}: different bytes'].append(n)
    summary = {k: len(v) for k, v in sorted(out.items())}
    res = dict(old=old_src, new=new_src, summary=summary, trees=dict(trees), notes=notes,
               differ={k: v[:40] for k, v in out.items() if 'same' not in k and not k.startswith(('t: changed', 't: with'))})
    print(json.dumps(res, indent=1))
    if report: json.dump(dict(res, all={k: v for k, v in out.items()}), open(report, 'w'), indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]; pools = None
    if '--pools' in a: i = a.index('--pools'); pools = tuple(a[i + 1:i + 3]); del a[i:i + 3]
    main(*a[:3], pools=pools)
