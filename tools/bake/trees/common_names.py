"""Write tools/bake/trees/common-names.csv: a species' common name as the councils give it, city by city, where that is not the
name names.csv gives it (the Atlas's vernacular, mostly). The readers (cities/<id>_trees.py) take it through
tree_inventory.with_common; names.csv is not changed.

  python tools/bake/trees/common_names.py .geo/melbourne .geo/sydney [tables.md]

The rule, decided on 5 December 2026: a species' common name is the one the councils give it most often, counted by trees
across both cities' inventories, where that name covers at least half of the trees that carry one and is neither a
cultivar's label nor a bare genus; otherwise names.csv's, as before. Where the two cities' councils differ, each city takes
its own councils' name: a city's own where it covers at least half of the city's trees that carry one, else both cities'
together, else names.csv's. Two names that each cover exactly half are no one name.

How it is read here:

- The trees counted are those each bake keeps (the reader's named(): standing, inside the map, one of a pair listed twice).
- A council's name for a tree is the common name it writes beside the botanical one; where it writes one name only and that
  is a common name (Casey's 'Kanooka'), that name (match_names.spelt_common). A botanical name in the common column
  ('Eucalyptus leucoxylon') or a word for no name ('Not Applicable', 'TBA') is no name; a genus alone ('Jacaranda') is a
  name, and a bare genus.
- A council's two names in one ('Liquidamber or Sweet Gum', 'Port Jackson or Rusty Fig') counts as whichever of them
  another council writes for the species or names.csv gives it, a species' name before its genus's ('Sweet Gum', 'Port
  Jackson Fig'); else as written, and it is never shown.
- Two forms are one name when they differ only in case, spaces, hyphens, full stops or apostrophes ('Lilly Pilly',
  'Lilly-pilly'), in a last 'tree' ('London Plane tree', 'Golden Raintree'), in 'leaved' for 'leaf' or 'barked' for 'bark'
  ('Broad Leaf Paperbark'), in the order of their words (Glen Eira's 'Box Brush'), or by a slip of a letter or two
  ('Irish Stawberry Tree', 'Weaping Myall').
- The form shown is the one most councils write, compared without case, then the one on most trees; a possessive's
  apostrophe that another of the species' names has is put back ("Hill's Fig" for the City of Sydney's 'Hills Fig'); each
  word capitalised where the council writes it all in capitals or all in small letters.
- A cultivar's label: a name in quotes; one holding the whole of a cultivar's epithet a council writes for the genus
  ('Capital Pear'); one most of whose trees are spelt with a cultivar while the species' trees spelt without one are most
  often given another ('Claret Ash' for Fraxinus angustifolia 'Raywoodii'); or a cultivar's word before another of the
  species' names or its genus's ('Golden Honeylocust', 'Golden Ash').
- A bare genus: the genus's botanical name; its common name as names.csv, genus-common.csv or trees.json give it now,
  except where genus-common.csv took that name from the species itself (Lophostemon's 'Brush Box', Tristaniopsis's
  'Kanooka'); or a one-word spelling names.csv maps to the genus alone ('Fig', 'Gum Tree', 'Liquidamber').
- Where the councils' name is names.csv's already, compared as above, names.csv's form stays and the table leaves it out.
- A genus keeps the name names.csv gives it (match_names' rule for genera), and so does a species whose common name was edited
  by hand there (a row whose `how` begins 'edited' and speaks of its common name).

Two guards added here, beyond the rule as decided, each listed with what it refused in the hand-over:
- a one-word name that ends the common names of two or more other taxa names a group, as a bare genus does ('Ironbark');
- a name another taxon holds is refused: one the Atlas gives that taxon ('Black Wattle', the councils' commonest name for
  Acacia melanoxylon, is the Atlas's for Acacia mearnsii; 'Red Gum' for Corymbia calophylla is Eucalyptus camaldulensis's),
  or one this table gives it on as many trees named so or more (the City of Sydney's 'Brush Cherry' for Syzygium
  paniculatum, beside Melbourne's councils' for Syzygium australe). A name names.csv gave another taxon from a council's
  own words, not the Atlas's, does not hold it (Abutilon × hybridum's 'Flax Leaf Paperbark', from one Glen Eira tree); each
  such is listed in the hand-over, and left as it is.

Reads only the cached inventories, the two name tables and the Atlas's answers match_names.py cached (<geo>/names/ala.json):
no request is made.
"""
import collections, csv, importlib, json, os, re, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cities.tree_inventory import NAMES_CSV, COMMON_CSV, NOT_A_NAME, clean, key, genus
from match_names import spelt_common, COMMON as GENUS_HAND

ROOT = os.path.dirname(os.path.dirname(B))
GENUS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genus-common.csv')
CITIES = ('melbourne', 'sydney')
SHARE = 0.5
COLUMNS = ['city', 'name', 'common', 'now', 'trees', 'named', 'share', 'by']
GENERIC = {'tree', 'trees', 'species', 'sp', 'spp', 'cv', 'cultivar', 'cultivars', 'hybrid', 'mixed', 'various', 'unknown'}
WORD = {'leaved': 'leaf', 'leafed': 'leaf', 'leaves': 'leaf', 'barked': 'bark', 'qld': 'queensland', 'nsw': 'new south wales',
        'nz': 'new zealand', 'wa': 'western australian', 'mt': 'mount'}
# words a cultivar's label puts before another of the species' names, or its genus's; and words only a cultivar's label has
CULTIVAR_WORDS = ('golden', 'gold', 'purple', 'purple leaf', 'dwarf', 'fastigiate', 'columnar', 'tortured', 'corkscrew', 'contorted')
CULTIVAR_ONLY = ('variegated',)
SMALL = {'of', 'and', 'the', 'in', 'or'}
NO_NAME = re.compile(r'tba|tbc|tbd|n/?a|unknown|unidentified|none|nil', re.I)
TWO = re.compile(r'\s+or\s+|\s*/\s*', re.I)


# ---- comparing names

def words(s):
    w = [x for x in re.split(r'[\s\-/]+', re.sub(r"[.'’,()]", '', (s or '').casefold())) if x]
    w = [y for x in w for y in WORD.get(x, x).split()]
    while len(w) > 1 and w[-1] in ('tree', 'trees'): w = w[:-1]
    return w


def nkey(s):
    """A common name made comparable: its words, normalised, run together, a last 'tree' left off ('Golden Raintree')."""
    k = ''.join(words(s))
    return re.sub(r'trees?$', '', k) or k


def okey(s):
    """The same without the order of its words."""
    return ' '.join(sorted(words(s)))


def lev(a, b):
    if abs(len(a) - len(b)) > 2: return 3
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def same(a, b):
    """One name: equal as compared above, or but for a slip of one letter in one word of six letters or more, its first
    letter kept ('Stawberry', 'Weaping'; not 'NZ' for 'NSW', nor 'Alder' for 'Elder')."""
    ka, kb = nkey(a), nkey(b)
    if not ka or not kb: return False
    if ka == kb or okey(a) == okey(b): return True
    wa, wb = words(a), words(b)
    if len(wa) != len(wb): return False
    diff = [(x, y) for x, y in zip(wa, wb) if x != y]
    return (len(diff) == 1 and min(len(diff[0][0]), len(diff[0][1])) >= 6 and diff[0][0][0] == diff[0][1][0]
            and lev(*diff[0]) <= 1)


def alternatives(f):
    """The names a council's two-in-one gives ('Port Jackson or Rusty Fig': 'Port Jackson Fig', 'Port Jackson', 'Rusty
    Fig'); [] for a form that gives one."""
    p = [x.strip() for x in TWO.split(f) if x.strip()]
    if len(p) != 2: return []
    a, b = p; head = b.split()[-1]
    return ([f'{a} {head}'] if len(b.split()) > 1 and not a.casefold().endswith(head.casefold()) else []) + [a, b]


def styled(s):
    """A council's form of a name, each word capitalised where it is written all in capitals or all in small letters
    ('LONDON PLANE', 'london plane'); a mixed form as written, its first letters raised ('London plane' to 'London Plane')."""
    s = clean(s)
    flat = s.isupper() or s.islower()
    s = ' '.join(w.lower() if i and w.lower() in SMALL else w[:1].upper() + (w[1:].lower() if flat else w[1:])
                 for i, w in enumerate(s.split()))
    return re.sub(r'(?<=[a-z]-)([A-Z])(?=[a-z])', lambda m: m.group(1).lower(), s)     # 'Lemon-scented', as the Atlas writes it


# ---- the councils' names, tree by tree

def cultivar(spelling):
    """The cultivar's epithet a council's botanical spelling names, in quotes or after cv., lower case; '' for none."""
    s = clean(spelling)
    m = re.search(r"'([^']{3,})'?", s) or re.search(r'"([^"]{3,})"?', s) or re.search(r'\bcv\.?\s+([A-Za-z][\w \-]{2,})', s, re.I)
    return m.group(1).strip().casefold() if m else ''


def botanical(s, genera):
    """Whether a council's 'common name' is a botanical name: a genus known here and an epithet, or 'sp.' (not a genus alone)."""
    w = clean(s).replace('×', ' ').split()
    if len(w) < 2 or w[0].casefold() not in genera: return False
    return w[1][:1].islower() or w[1].casefold().rstrip('.') in ('sp', 'spp', 'x')


def council_name(t, name, how, genera):
    """The common name a council gives tree `t` of species `name`, as written, or ''. A botanical name misspelt as a common
    one ('Euonomys Japonicus') is no name either: two words, each within two letters of the accepted name's."""
    c = clean(t.common) or (clean(spelt_common(t.spelling, name, how)) if how else '')
    if not c or NOT_A_NAME.match(c) or NO_NAME.fullmatch(c) or botanical(c, genera) or not re.search(r'[A-Za-z]{2}', c): return ''
    w, a = c.casefold().split(), name.casefold().replace('× ', '').split()
    if len(w) == 2 == len(a) and len(w[0]) >= 5 and lev(w[0], a[0]) <= 2 and lev(w[1], a[1]) <= 2: return ''
    return c


def read_tables():
    """names.csv by spelling; the genera's names that are bare (but for trees.json's names now, added in decide); the genera
    genus-common.csv lent a species' name; the species whose common name was edited by hand; the genera known; names.csv's
    common names, by taxon."""
    rows = {}
    with open(NAMES_CSV, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f): rows[key(r['spelling'])] = r
    bare, lent = collections.defaultdict(set), set()
    with open(GENUS_CSV, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['from'].startswith('species'): lent.add(r['genus'])
            elif r['common']: bare[r['genus']].add(nkey(r['common']))
    for g, c in GENUS_HAND.items(): bare[g].add(nkey(c))
    for r in rows.values():
        if r['rank'] != 'genus' or not r['name']: continue
        bare[r['name']].add(nkey(r['name']))
        # a spelling that names the genus in one word ('Gum', 'Gum Tree', 'Maple sp.'), not a species' name it was matched no
        # further than the genus by ('Lemon Bottlebrush')
        w = [x for x in words(r['spelling']) if x.rstrip('.') not in GENERIC]
        if len(w) == 1 and not re.search(r"['\"]", r['spelling']): bare[r['name']].add(w[0])
    edited = {r['name'] for r in rows.values() if r['how'].startswith('edited') and 'common name' in r['how']}
    genera = {genus(r['name']).casefold() for r in rows.values() if r['name']}
    commons = collections.defaultdict(set)
    for r in rows.values():
        if r['name'] and r['common']: commons[r['name']].add(r['common'])
    return rows, bare, lent, edited, genera, commons


def atlas_names(geos):
    """The Atlas's common name for each accepted name it was asked about by that name, from match_names.py's cache."""
    from cities.tree_inventory import display
    out = {}
    for geo in geos:
        p = os.path.join(geo, 'names', 'ala.json')
        if not os.path.exists(p): continue
        for k, d in json.load(open(p)).items():
            if not k.startswith('searchByClassification') or not isinstance(d, dict) or not d.get('vernacularName'): continue
            q = k.split('scientificName=', 1)[1]
            if q == d.get('scientificName'): out.setdefault(display(q), d['vernacularName'])
    return out


def count(geos):
    """Each city's trees, by accepted name: how many, of which rank, the common name trees.json gives each now, and for each
    species the councils' forms by trees, by council, and beside a cultivar's spelling or not."""
    rows, _, _, _, genera, _ = read_tables()
    out = {}
    for city, geo in zip(CITIES, geos):
        mod = importlib.import_module(f'cities.{city}_trees')
        b = json.load(open(os.path.join(ROOT, 'shared', 'cities', f'{city}.json')))['bounds']
        trees, src, drops, total, nm, gen, *_ = mod.named(os.path.join(geo, 'misc'), (b['south'], b['west'], b['north'], b['east']))
        c = dict(forms=collections.defaultdict(collections.Counter), cv=collections.defaultdict(collections.Counter),
                 by=collections.defaultdict(set), trees=collections.Counter(), now={}, rank={}, cultivars=collections.defaultdict(set))
        for t, s, (n, cm, rk) in zip(trees, src, nm):
            if not n: continue
            c['trees'][n] += 1; c['rank'][n] = rk
            if n not in c['now'] and cm: c['now'][n] = cm          # tree_hook: the first common name given
            cv = cultivar(t.spelling)
            if cv: c['cultivars'][genus(n)].add(cv)
            if rk != 'species': continue
            f = council_name(t, n, rows.get(key(t.spelling), {}).get('how', ''), genera)
            if not f: continue
            c['forms'][n][f] += 1; c['by'][f].add(mod.COUNCILS[s][0])
            if cv: c['cv'][n][f] += 1
        out[city] = c
    return out


# ---- the rule

def judge(n, forms, cv, now, ctx, written):
    """The councils' name for species n from `forms` (form: trees): (form shown, trees named, share, '', form) where one wins,
    else (None, 0, 0, why not, the form that came first where one did). The form shown is chosen among `written`, the forms
    both cities' councils give n."""
    tot = sum(forms.values())
    if not tot: return None, 0, 0, 'no council names it', ''
    G = ctx['G']
    grp = collections.Counter(); cvg = collections.Counter(); members = collections.defaultdict(list)
    for f, v in forms.items(): g = G.of(n, f); grp[g] += v; cvg[g] += cv[f]; members[g].append(f)
    (g, v), *rest = grp.most_common(2)
    if v < SHARE * tot or (rest and rest[0][1] == v): return None, 0, 0, f'no name for more than half ({v} of {tot})', ''
    shown = [f for f in written if G.of(n, f) == g and not alternatives(f)]
    if not shown: return None, 0, 0, f'two names in one ({members[g][0]})', members[g][0]
    # the form most councils write, compared without case; then the one on most trees
    cs, tr = collections.defaultdict(set), collections.Counter()
    for f in shown: cs[f.casefold()] |= ctx['by'][f]; tr[f.casefold()] += written[f]
    best = max(cs, key=lambda x: (len(cs[x]), tr[x], x))
    form = styled(max((f for f in shown if f.casefold() == best), key=lambda f: (written[f], f)))
    # a possessive's apostrophe the council left out, where another of the species' names has it ('Hills Fig')
    pos = {w.replace("'", '').casefold(): w for f in written for w in clean(f).split() if re.fullmatch(r"[A-Za-z]+'s", w)}
    form = ' '.join(styled(pos[w.casefold()]) if w.casefold() in pos else w for w in form.split())
    gen = genus(n); bare = ctx['bare'].get(gen, set()) | {nkey(gen)}
    if any(nkey(f) in bare for f in members[g]): return None, 0, 0, f'a bare genus ({form})', form
    if any(re.search(r"(^|\s)['\"]", f) for f in members[g]): return None, 0, 0, f"a cultivar's label ({form})", form
    low = ' ' + ' '.join(words(form)) + ' '
    if any(len(e) >= 4 and f' {" ".join(words(e))} ' in low for e in ctx['cultivars'].get(gen, ())):
        return None, 0, 0, f"a cultivar's label ({form})", form
    plain = collections.Counter({h: grp[h] - cvg[h] for h in grp if grp[h] > cvg[h]})
    if cvg[g] * 2 > v and plain and plain.most_common(1)[0][0] != g: return None, 0, 0, f"a cultivar's label ({form})", form
    w = words(form)
    if w and w[0] in CULTIVAR_ONLY: return None, 0, 0, f"a cultivar's label ({form})", form
    for cwd in CULTIVAR_WORDS:
        cw = cwd.split()
        if w[:len(cw)] == cw and len(w) > len(cw):
            rest = ''.join(w[len(cw):])
            if rest == nkey(now) or rest in bare or any(rest == nkey(f) for h in grp if h != g for f in members[h]):
                return None, 0, 0, f"a cultivar's label ({form})", form
    # a slip of spelling: a word no other taxon's names have, a letter or two from a word of names.csv's name for the species,
    # from one its councils write on more trees, or from one other taxa's names have ('Quangdong' beside 'Eumundi Quandong', 'Papper-bark' beside 'Swamp
    # Paper-bark'); not one the other begins ('Coastal', 'Coast')
    ref = {y for f in [now] + sorted(ctx['commons'].get(n, ())) for y in words(f)}
    wc = collections.Counter()
    for f, k in written.items():
        for y in set(words(f)): wc[y] += k
    for x in w:
        if x in ref or ctx['vocab'].get(x, set()) - {n}: continue
        near = [y for y in ref | set(wc) if y != x and y[0] == x[0] and not (x.startswith(y) or y.startswith(x))
                and lev(x, y) <= (1 if min(len(x), len(y)) <= 3 else 2)
                and (y in ref or wc[y] > wc[x] or ctx['vocab'].get(y, set()) - {n})]
        if near: return None, 0, 0, f"a slip of spelling ({form}: {x} for {min(near, key=lambda y: (lev(x, y), y))})", form
    return form, tot, v / tot, '', form


class Groups:
    """The councils' forms joined into names, species by species: forms that are one name (same()) are one group."""
    def __init__(self, forms):
        self.up = {}
        for n, fs in forms.items():
            fs = list(fs)
            for i, a in enumerate(fs):
                for b in fs[i + 1:]:
                    if same(a, b): self.join((n, a), (n, b))
    def find(self, x):
        while self.up.setdefault(x, x) != x: self.up[x] = self.up[self.up[x]]; x = self.up[x]
        return x
    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b: self.up[b] = a
    def of(self, n, f): return self.find((n, f))


def decide(counts, bare, lent, edited, commons, atlas):
    """{city: {name: row}} for every taxon a city's trees name: the common name now and after, and why it stays."""
    # the genus's names now are bare too, unless genus-common.csv lent the genus the species' own name
    bare = {g: set(v) for g, v in bare.items()}
    for c in counts.values():
        for n, now in c['now'].items():
            if c['rank'][n] == 'genus' and n not in lent: bare.setdefault(n, set()).add(nkey(now))
    # a council's two names in one: its trees counted to the one of them another council writes, or names.csv gives, a
    # species' name before its genus's ('Liquidamber or Sweet Gum' as Sweet Gum, though Wyndham writes 'Liquidamber')
    plain = collections.defaultdict(list)
    for c in counts.values():
        for n, fs in c['forms'].items(): plain[n] += [f for f in fs if not alternatives(f)]
        for n, now in c['now'].items(): plain[n].append(now)
    for c in counts.values():
        for n, fs in c['forms'].items():
            for f in [f for f in fs if alternatives(f)]:
                g = bare.get(genus(n), set()) | {nkey(genus(n))}
                alts = sorted(alternatives(f), key=lambda a: nkey(a) in g)          # stable: a genus's name last
                m = next((p for a in alts for p in plain[n] if same(a, p)), None)
                if not m: continue
                fs[m] += fs.pop(f)
                if f in c['cv'][n]: c['cv'][n][m] += c['cv'][n].pop(f)
    both = dict(forms=collections.defaultdict(collections.Counter), cv=collections.defaultdict(collections.Counter),
                by=collections.defaultdict(set), cultivars=collections.defaultdict(set))
    for c in counts.values():
        for n, ctr in c['forms'].items(): both['forms'][n].update(ctr)
        for n, ctr in c['cv'].items(): both['cv'][n].update(ctr)
        for f, s in c['by'].items(): both['by'][f] |= s
        for g, s in c['cultivars'].items(): both['cultivars'][g] |= s
    # the words of every taxon's names, councils' and names.csv's, each to the taxa whose names have it
    vocab = collections.defaultdict(set)
    for n, fs in both['forms'].items():
        for f in fs:
            for x in words(f): vocab[x].add(n)
    for n, cs in commons.items():
        for c in cs:
            for x in words(c): vocab[x].add(n)
    ctx = dict(G=Groups(both['forms']), by=both['by'], cultivars=both['cultivars'], bare=bare, vocab=vocab, commons=commons)
    out = {}
    for city, c in counts.items():
        out[city] = {}
        for n, trees in c['trees'].items():
            now = c['now'].get(n, '')
            row = dict(city=city, name=n, now=now, trees=trees, rank=c['rank'][n], common=now, named=0, share='', by='', why='')
            out[city][n] = row
            if c['rank'][n] != 'species': row['why'] = 'a genus: its rule stays'; continue
            if n in edited: row['why'] = 'edited by hand'; continue
            form, tot, share, why, won = judge(n, c['forms'][n], c['cv'][n], now, ctx, both['forms'][n])
            by = city
            if not form and not (won and same(won, now)):
                form, tot, share, why2, won2 = judge(n, both['forms'][n], both['cv'][n], now, ctx, both['forms'][n])
                by = 'both'
                if not form: why = why if why2 == why else f'here {why}; both cities {why2}'; won = won or won2
            if not form:
                row.update(why='the councils agree with it' if won and same(won, now) else why); continue
            row.update(named=tot, share=f'{share:.2f}', by=by, form=form)
            if same(form, now): row['why'] = 'the councils agree with it'
            else: row['common'] = form
    guard(out, both['forms'], commons, atlas)
    return out


def support(forms, name):
    return sum(v for f, v in forms.items() if same(f, name))


def guard(out, forms, commons, atlas):
    """The two guards: a group's name, and another taxon's name (see the module's notes). Refusals are kept on the row."""
    heads = collections.defaultdict(set)     # the last word of each taxon's common name, now and after
    for city in CITIES:
        for n, r in out[city].items():
            for c in {r['now'], r['common']} - {''}:
                w = words(c)
                if len(w) > 1: heads[w[-1]].add(n)
    carried = collections.defaultdict(set)   # every name a taxon carries: names.csv's, and this table's
    for n, cs in commons.items(): carried[n] |= cs
    for city in CITIES:
        for n, r in out[city].items(): carried[n] |= {r['now'], r['common']} - {''}
    for city in CITIES:
        for n, r in out[city].items():
            if r['common'] == r['now']: continue
            w = words(r['common'])
            if len(w) == 1 and len(heads[w[0]] - {n}) >= 2:
                r.update(common=r['now'], why=f"a group's name ({r['form']})", guard='group'); continue
            mine = support(forms[n], r['common'])
            others = {m: max(support(forms[m], c) for c in cs if same(c, r['common']))
                      for m, cs in carried.items() if m != n and any(same(c, r['common']) for c in cs)}
            strong = {m: v for m, v in others.items() if same(atlas.get(m, ''), r['common']) or v >= mine}
            if strong:
                r.update(common=r['now'], why=f"another taxon's name ({r['form']}: {', '.join(sorted(strong))})", guard='taken',
                         against=strong, mine=mine)
            elif others:
                r.update(slip=others, mine=mine)


# ---- the table and the hand-over

def write(dec, path=COMMON_CSV):
    rows = [r for city in CITIES for r in sorted(dec[city].values(), key=lambda r: (-r['trees'], r['name'])) if r['common'] != r['now']]
    with open(path + '.part', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLUMNS, extrasaction='ignore', lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow(r)
    os.replace(path + '.part', path)
    return rows


def markdown(dec, path, top=100, over=200):
    """The hand-over's tables: the `top` commonest taxa across both cities, the name now and after in each; every taxon of
    more than `over` trees across both cities whose name changes; the species of as many whose councils' name was refused; every
    refusal by the two guards, with the other taxon's trees named so; and every new name another taxon also carries."""
    names = set(dec['melbourne']) | set(dec['sydney'])
    tot = {n: sum(dec[c][n]['trees'] for c in CITIES if n in dec[c]) for n in names}
    order = sorted(names, key=lambda n: (-tot[n], n))
    def cell(n, c, f): return dec[c][n][f] if n in dec[c] else ''
    L = ['| | Taxon | Trees, Melbourne | Trees, Sydney | Name now | After, Melbourne | After, Sydney |', '|--:|---|--:|--:|---|---|---|']
    for i, n in enumerate(order[:top], 1):
        now = ' / '.join(sorted({dec[c][n]['now'] or '—' for c in CITIES if n in dec[c]}))
        aft = []
        for c in CITIES:
            if n not in dec[c]: aft.append(''); continue
            r = dec[c][n]; aft.append(f"**{r['common']}**" if r['common'] != r['now'] else (r['common'] or '—'))
        L.append(f"| {i} | *{n}* | {cell(n, 'melbourne', 'trees')} | {cell(n, 'sydney', 'trees')} | {now} | {aft[0]} | {aft[1]} |")
    L += ['', '| Taxon | City | Trees | Name now | Name after | Trees the councils name | Share | Counted in |', '|---|---|--:|---|---|--:|--:|---|']
    for n in order:
        for c in CITIES:
            r = dec[c].get(n)
            if r and tot[n] > over and r['common'] != r['now']:
                L.append(f"| *{n}* | {c.title()} | {r['trees']} | {r['now'] or '—'} | {r['common']} | {r['named']} | {r['share']} | "
                         f"{'its own councils' if r['by'] == c else 'both cities'} |")
    L += ['', '| Taxon | City | Trees | Name kept | Why |', '|---|---|--:|---|---|']
    for n in order:
        for c in CITIES:
            r = dec[c].get(n)
            if (r and tot[n] > over and r['rank'] == 'species' and r['why'] and r['why'] != 'the councils agree with it'
                    and not r['why'].startswith('no council')):
                L.append(f"| *{n}* | {c.title()} | {r['trees']} | {r['now'] or '—'} | {r['why']} |")
    L += ['', '| Taxon | City | Trees | Name kept | Refused | Its trees named so | The other taxon, and its trees named so |',
          '|---|---|--:|---|---|--:|---|']
    for n in order:
        for c in CITIES:
            r = dec[c].get(n)
            if r and r.get('guard'):
                ag = '; '.join(f'*{m}* {v}' for m, v in sorted(r.get('against', {}).items()))
                L.append(f"| *{n}* | {c.title()} | {r['trees']} | {r['now'] or '—'} | {r['form']} ({r['guard']}) | {r.get('mine', '')} | {ag} |")
    L += ['', '| Taxon | City | Trees | Name after | Its trees named so | Also carried by, and its trees named so |', '|---|---|--:|---|--:|---|']
    for n in order:
        for c in CITIES:
            r = dec[c].get(n)
            if r and r.get('slip') and r['common'] != r['now']:
                L.append(f"| *{n}* | {c.title()} | {r['trees']} | {r['common']} | {r['mine']} | "
                         f"{'; '.join(f'*{m}* {v}' for m, v in sorted(r['slip'].items()))} |")
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def main(geos, md=None):
    counts = count(geos)
    rows, bare, lent, edited, genera, commons = read_tables()
    dec = decide(counts, bare, lent, edited, commons, atlas_names(geos))
    out = write(dec)
    for city in CITIES:
        ch = [r for r in out if r['city'] == city]
        g = collections.Counter(r.get('guard') for r in dec[city].values() if r.get('guard'))
        print(city, 'species', sum(1 for r in dec[city].values() if r['rank'] == 'species'), 'renamed', len(ch),
              'trees renamed', sum(r['trees'] for r in ch), 'of', sum(r['trees'] for r in dec[city].values()), 'guards', dict(g))
    if md: markdown(dec, md)
    return dec


if __name__ == '__main__':
    main(sys.argv[1:3], sys.argv[3] if len(sys.argv) > 3 else None)
