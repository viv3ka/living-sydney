"""How fast trees grow, for the map's years slider: fits tools/years/tree_growth.json, which bake_trees.py reads. Run again only when a source changes.

    PY tools/years/tree_growth.py .geo/melbourne/misc

A tree's height goes up as a power of its age, height = today's x (age then / age today)^b, and its crown's width as the power `wide` x b. Over the
ages on record that follows the trees as closely as a curve that levels off (Chapman-Richards), and it needs no greatest height, which
for a street tree depends on its site more than its species. Two sources, each with a tree's age, trunk, height and crown:
  usfs  the Urban Tree Database (McPherson, van Doorn and Peper 2016, RDS-2016-0005, public domain): 14,487 street and park trees in 17 American
        cities, many of them Melbourne's and Sydney's street trees too. Each species in each city has its own level, so that b is how
        a tree grows and not which cities plant tall ones
  pp    the City of Port Phillip's trees (CC BY 2.5 AU), 46,000 with a planting year. Those before 2000 are in round decades, so are partly the council's estimate
`b` is by genus, the mean of the two, drawn toward the mean of all genera where trees are few. `trunk` and `height` give a tree's likely age from
either: log age = m x log size + c, fitted with age as the unknown on Port Phillip's trees up to TRUNK and HEIGHT, and carried on past them, since past them its
years stop going back. An American tree is as thick in little more than half the time, so those stand in only for a genus Port Phillip has few of, slowed to match.
"""
import collections, csv, json, math, os, random, statistics, sys, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tree_growth.json')
sys.path[:0] = [os.path.join(HERE, '..', 'bake')]
FEW, LEAST = 40, 30   # a genus with FEW trees is drawn halfway to the mean of all; under LEAST it has no numbers of its own
TRUNK, HEIGHT = 60, 12 # cm and metres: the biggest trees whose ages are fitted. Port Phillip calls its thicker trees 80 or 90 years old however thick they are
# Avenues whose planting is documented (shared/history/<id>.json, "plantings"), as (genus, the middle trunk in cm of its trees over 50, their age in 2026). Past those
# 60 cm the line makes each of them too young by about the same share: a trunk slows with age. `old` is that share, coming in between OLD's two widths
OLD, AVENUES = (40, 80), [('Ulmus', 65, 113, 'Royal Parade'), ('Ulmus', 68, 138, 'St Kilda Road'), ('Ulmus', 90, 131, 'Flagstaff Gardens'), ('Ficus', 125, 96, 'Hyde Park')]
SURVEYED = 2021       # Port Phillip's file

def usfs(misc):
    """(genus, group, age, trunk cm, height m, crown m) of each tree with them all; the group is its species and city."""
    z = zipfile.ZipFile(os.path.join(misc, 'usfs-utd-RDS-2016-0005.zip')); out = []
    for r in csv.DictReader(z.read('Data/TS3_Raw_tree_data.csv').decode('latin-1').splitlines()):
        try: a, d, h, c = (float(r[k]) for k in ('Age', 'DBH (cm)', 'TreeHt (m)', 'AvgCdia (m)'))
        except ValueError: continue
        if min(a, d, h, c) > 0: out.append((r['ScientificName'].split()[0], r['ScientificName'] + r['Region'], a, d, h, c))
    return out

def port_phillip(misc):
    """The same of Port Phillip's trees from five years old: younger ones are all entered as 3 m."""
    from cities import melbourne_trees as M, tree_inventory as T
    names = T.load_names(); out = []; i = next(k for k, c in enumerate(M.COUNCILS) if c[0] == 'port-phillip-trees-2022')
    for fname, rows, fn in M.COUNCILS[i][4]:
        for raw in rows(misc):
            t = fn(raw)
            if isinstance(t, str) or not (t.planted and t.h and t.dbh and t.crown) or t.h > 50 or t.dbh > 300 or SURVEYED - t.planted < 5: continue
            g = T.genus(names.get(T.key(t.spelling), ('', '', ''))[0])
            if g: out.append((g, g, float(SURVEYED - t.planted), t.dbh, t.h, t.crown))
    return out

def slope(x, y, groups):
    """The slope of y on x with a level for each group, fitted again without what lies far off; and how many trees it kept."""
    x, y = np.asarray(x, float), np.asarray(y, float); keep = np.ones(len(x), bool); _, g = np.unique(groups, return_inverse=True)
    for _ in range(4):
        n = np.maximum(np.bincount(g[keep], minlength=g.max() + 1), 1); mx, my = (np.bincount(g[keep], v[keep], g.max() + 1) / n for v in (x, y))
        dx, dy = x - mx[g], y - my[g]; s = (dx[keep] ** 2).sum()
        if s < 1e-9: return None, 0
        b = float((dx[keep] * dy[keep]).sum() / s); r = dy - b * dx; keep = abs(r) < 2.5 * max(1.4826 * np.median(abs(r[keep])), .1)   # at least that, since a council rounds
    return b, int(keep.sum())

def line(x, y):
    """(m, c) of y = m x + c, fitted again without what lies far off."""
    m, _ = slope(x, y, np.zeros(len(x))); r = np.asarray(y) - m * np.asarray(x); return m, float(np.median(r))

def fit(U, P):
    by = [collections.defaultdict(list) for _ in range(2)]
    for d, rows in zip(by, (U, P)):
        for r in rows: d[r[0]].append(r); d['*'].append(r)
    L = lambda rows, k: np.log([r[k] for r in rows])
    def power(k):
        """Each genus's exponent of column k on age, and all genera's."""
        every = statistics.mean(slope(L(d['*'], 2), L(d['*'], k), [r[1] for r in d['*']])[0] for d in by); out = {'*': every}
        for g in set(by[0]) | set(by[1]):
            got = [slope(L(d[g], 2), L(d[g], k), [r[1] for r in d[g]]) for d in by if len(d[g]) >= LEAST]; got = [(b, n) for b, n in got if n >= LEAST]
            if g != '*' and got: n = sum(n for _, n in got); out[g] = (statistics.mean(b for b, _ in got) * n + every * FEW) / (n + FEW)
        return out
    def ages(k, most):
        """Each genus's (m, c) for log age from column k: Port Phillip's trees no bigger than `most`, or the American ones moved by what sets the two apart as a whole."""
        small = [{g: [r for r in rows if r[k] <= most] for g, rows in d.items()} for d in by]; fit1 = lambda rows: line(L(rows, k), L(rows, 2)); (ma, ca), (mp, cp) = (fit1(d['*']) for d in small); out = {'*': [mp, cp]}
        for g in set(by[0]) | set(by[1]):
            n = [len(d.get(g, [])) for d in small]
            if g == '*' or max(n) < LEAST: continue
            m, c = fit1(small[1][g]) if n[1] >= LEAST else (lambda q: (q[0] + mp - ma, q[1] + cp - ca))(fit1(small[0][g])); t = max(n[1], n[0] if n[1] < LEAST else 0); w = t / (t + FEW); out[g] = [m * w + mp * (1 - w), c * w + cp * (1 - w)]
        return out
    h, c = power(4), power(5); T = ages(3, TRUNK); old = [(a / math.exp(T[g][0] * math.log(d) + T[g][1]), w) for g, d, a, w in AVENUES]
    return dict(b=h, wide=c['*'] / h['*'], old=math.exp(statistics.mean(math.log(s) for s, _ in old)), avenues=old, trunk=T, height=ages(4, HEIGHT), trees={g: [len(by[0][g]), len(by[1][g])] for g in h})

def check(U, P):
    """On a fifth of Port Phillip's trees kept back from the fit: how far off the age guessed from trunk or height is."""
    R = random.Random(1); cut = lambda rows: (lambda s: ([r for i, r in enumerate(rows) if i not in s], [r for i, r in enumerate(rows) if i in s]))(set(R.sample(range(len(rows)), len(rows) // 5)))
    pa, pb = cut(P); F = fit(U, pa); ok = [lambda r: r[3] <= TRUNK, lambda r: r[4] <= HEIGHT]
    for (what, k), q in zip((('trunk', 3), ('height', 4)), ok):
        e = [(lambda q: q[0] * math.log(r[k]) + q[1] - math.log(r[2]))(F[what].get(r[0], F[what]['*'])) for r in filter(q, pb)]
        print(f'  age from {what}, {len(e)} trees: half within {100 * (math.exp(statistics.median(map(abs, e))) - 1):.0f}%, on the whole {100 * (math.exp(statistics.median(e)) - 1):+.0f}%')

if __name__ == '__main__':
    U, P = usfs(sys.argv[1]), port_phillip(sys.argv[1]); print(len(U), 'American trees,', len(P), "of Port Phillip's"); check(U, P); F = fit(U, P)
    both = [(slope(np.log([r[2] for r in a]), np.log([r[4] for r in a]), [r[1] for r in a])[0], slope(np.log([r[2] for r in b]), np.log([r[4] for r in b]), [r[1] for r in b])[0], g)
            for g in F['b'] if g != '*' for a, b in [([r for r in U if r[0] == g], [r for r in P if r[0] == g])] if len(a) >= 60 and len(b) >= 100]
    print('genera in both, American and Port Phillip:', ', '.join(f'{g} {a:.2f} {b:.2f}' for a, b, g in sorted(both, key=lambda t: t[2])))
    r3 = lambda v: round(v, 3); out = dict(about='Made by tools/years/tree_growth.py, which says what these are and where they come from.', wide=r3(F['wide']), old=[*OLD, r3(F['old'])],
        b={g: r3(v) for g, v in sorted(F['b'].items())}, trunk={g: list(map(r3, v)) for g, v in sorted(F['trunk'].items())}, height={g: list(map(r3, v)) for g, v in sorted(F['height'].items())})
    with open(OUT, 'w') as f: f.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}\n')
    print('documented age over the line\'s', [(w, round(s, 2)) for s, w in F['avenues']], 'all', round(F['old'], 2)); print(len(F['b']) - 1, 'genera; all', F['b']['*'], 'wide', F['wide']); print(sorted(((round(v, 2), g) for g, v in F['b'].items())))
    for what in ('trunk', 'height'): print(what, {g: [round(math.exp(F[what][g][0] * math.log(x) + F[what][g][1])) for x in ((10, 30, 60, 100, 150) if what == 'trunk' else (3, 6, 10, 15, 20, 30))] for g in ('*', 'Platanus', 'Ulmus', 'Eucalyptus', 'Ficus', 'Phoenix', 'Corymbia', 'Quercus', 'Acacia')})
