"""Write tools/bake/trees/names.csv for a city's council trees: each council's spelling to the accepted botanical name and a
common name, with how the match was made. One table for both cities, added to and not replaced: rows of the other city's
spellings are kept, a spelling the other city's councils also use keeps its row as it stands (only its sources grow), and
an accepted name already in the table keeps its common name and a hybrid's ×, so a second city adds rows and changes none.

  CITY=melbourne python tools/bake/trees/match_names.py .geo/melbourne

Matching, in order, for each spelling the city's readers (cities/<id>_trees.py) give a standing tree inside the map:

1. A word that is no plant's name ('Unknown', 'Not Specified', 'Natives - mixed') maps to nothing.
2. A botanical spelling is cut to its genus and species epithet (cultivars, subspecies and varieties fold into the species;
   a named hybrid keeps its ×) and put to the Atlas of Living Australia's name matching (APC for Australian plants, with the
   Catalogue of Life and others behind it). An exact or canonical match is taken, a synonym as its accepted name. A fuzzy
   match is taken when it differs from the spelling by a letter or two (difflib ratio 0.8 or more). A match to the genus alone
   (the Atlas knows no such species: 'Callistemon Harkness', a cultivar written as a species) keeps the genus.
3. A spelling that is no botanical name is taken as a common name ('Kanooka', 'Chinese Elm'): first as the other councils pair
   it with a botanical name in their own files (one accepted species for 80% or more of 5 or more trees); then by the Atlas's
   vernacular index; then, at genus level, as the councils pair it (one genus for 90% or more); then by the list HAND below.
   Before that, a botanical spelling whose genus the Atlas does not know is mended to the one genus within a letter or two
   that it accepted here ('Qurecus' to Quercus), and a field holding a common and a botanical name is read by its botanical
   part; each is asked again. Where the Atlas gives only the genus, or nothing, GBIF's backbone taxonomy is asked how the
   species is spelt (exactly, or within a letter or two), and the Atlas asked again for that spelling; a species GBIF holds
   and the Atlas does not (Zelkova serrata, Acer platanoides) keeps GBIF's spelling. GBIF's synonymy is followed only within
   the genus and only to a species the Atlas holds: it sends cultivated hybrids astray (Prunus × blireana to Prunus bifrons).
4. What none of these settles maps to nothing, and the script lists it.

A row of names.csv corrected by hand, its `how` beginning 'edited', is kept as it stands when the script runs again.

The common name is the Atlas's for the accepted taxon (not its genus's, nor a cultivar's label); for two genera, COMMON below;
else, for a species, the one the councils give it most often, or the council's spelling where that is a common name; for a
genus, the councils' common name where two in three of the trees they name agree on it; and for a genus still without one,
the name chosen in genus-common.csv, where GBIF's English names from the Catalogue of Life, ITIS or GRIN, or the species that
makes up three quarters of the genus's trees named here, bear it out (genus_names). Requests: one a second
at most to each service, each answer cached in <cache>/names/ala.json and gbif.json, a generic client name, nothing else sent.
"""
import collections, csv, difflib, importlib, json, os, re, sys, time, unicodedata
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B)
from cities.tree_inventory import NAMES_CSV, NAMES_COLUMNS, NOT_A_NAME, binomial, clean, display, key

ALA = 'https://api.ala.org.au/namematching/api/'
GBIF = 'https://api.gbif.org/v1/'
UA = {'User-Agent': 'open-data-client/1.0'}

# Common names (and a few misspellings) that neither the councils' pairs nor the Atlas settle, each to the one taxon it names in
# a Victorian council's tree list: a species where the name (or the cultivar it names) belongs to one species, a genus where it names a group
# ('Eucalypt', 'Cypress Pine'). Ambiguous names ('She Oak', 'Cedar', 'Japanese Elm', 'Palm') are left out. Each is listed in
# the hand-over; delete a row here to leave its trees unnamed. The Atlas still gives the accepted name of each.
HAND = {
    # species, often through the cultivar the name gives
    'chanteclaire pear': 'Pyrus calleryana', 'canticleer pear': 'Pyrus calleryana', 'aristocrat pear': 'Pyrus calleryana',
    'aristrocrat pear': 'Pyrus calleryana', 'aristocrat callery pear': 'Pyrus calleryana', 'callery ornamental pear': 'Pyrus calleryana',
    'capital ornamental pear': 'Pyrus calleryana', 'willow leaf pear': 'Pyrus salicifolia', 'pashia pear': 'Pyrus pashia',
    'blireana plum': 'Prunus x blireana', 'double rose cherryplum': 'Prunus x blireana', 'black cherry plum': 'Prunus cerasifera',
    "elvin's plum": 'Prunus cerasifera', 'fastigiate purple-leafed plum': 'Prunus cerasifera', 'portugese laurel': 'Prunus lusitanica',
    'bechtel crab apple': 'Malus ioensis', "betchel's crab apple": 'Malus ioensis',
    'mop top robinia': 'Robinia pseudoacacia', 'frisia black locust': 'Robinia pseudoacacia',
    'honey locust cultivar': 'Gleditsia triacanthos', 'honeylocus': 'Gleditsia triacanthos',
    'willow myrtle/peppermint': 'Agonis flexuosa', 'variegated willow myrtle': 'Agonis flexuosa',
    'black she -oak': 'Allocasuarina littoralis', 'swamp she-oak': 'Casuarina glauca',
    'feijoa/ pineapple guava': 'Acca sellowiana', 'fiejoa': 'Acca sellowiana',
    'lemonscentedtea-tr,leptospermumpetersoni': 'Leptospermum petersonii', 'prickly tea tree': 'Leptospermum continentale',
    'fastigiate maidenhair tree': 'Ginkgo biloba', 'pinchushion hakea': 'Hakea laurina', 'european black pine': 'Pinus nigra',
    'upright italian cypress': 'Cupressus sempervirens', 'golden monterey cypress': 'Cupressus macrocarpa',
    'west. aust. red flowering gum': 'Corymbia ficifolia', 'red bloodwood': 'Corymbia gummifera',
    'small-leaved lime': 'Tilia cordata', 'paper birch': 'Betula papyrifera', 'cut leaf birch': 'Betula pendula',
    "'crimson sentry' norway maple": 'Acer platanoides', 'sensation maple': 'Acer negundo', 'box elder cultivar': 'Acer negundo',
    'variegated box elder': 'Acer negundo', 'weeping european ash': 'Fraxinus excelsior', 'narrow leaf ash': 'Fraxinus angustifolia',
    'variegated chinese elm': 'Ulmus parvifolia', 'green vase zelkova': 'Zelkova serrata', 'empress tree': 'Paulownia tomentosa',
    'foxglove tree': 'Paulownia tomentosa', 'port wine magnolia': 'Michelia figo', 'variegated queensland box': 'Lophostemon confertus',
    'purple-leaved ti kouka': 'Cordyline australis', 'chinese liquidambar': 'Liquidambar formosana', 'sengal date palm': 'Phoenix reclinata',
    'kanuka': 'Kunzea ericoides', 'common broom': 'Cytisus scoparius', 'purple sticky hop bush': 'Dodonaea viscosa',
    'narrow leaf bower wattle': 'Acacia cognata', 'broad leaf paperbark': 'Melaleuca quinquenervia',
    'broad-leavepaperbark,mela. quinquenervia': 'Melaleuca quinquenervia', 'snow in summer, flax leaf paperbark': 'Melaleuca linariifolia',
    'mugga ironbark, red ironbark': 'Eucalyptus sideroxylon', 'forest redgum': 'Eucalyptus tereticornis', 'red forest gum': 'Eucalyptus tereticornis',
    'coastal manna gum': 'Eucalyptus viminalis', 'silver or buxton gum': 'Eucalyptus crenulata', 'gungaroo': 'Eucalyptus caesia',
    'coral gum, coolgardie gum': 'Eucalyptus torquata', 'wallangara gum': 'Eucalyptus scoparia', 'narrow leaved peppermint': 'Eucalyptus radiata',
    'large fruited yellow gumlarge fruited ye': 'Eucalyptus leucoxylon', 'little spotty': 'Eucalyptus mannifera',
    'dwarf red spotted gum': 'Eucalyptus mannifera', 'dwarf brittle gum': 'Eucalyptus mannifera', 'little snowman': 'Eucalyptus pauciflora',
    'dwarf snow gum': 'Eucalyptus pauciflora',
    # a genus: the word names a group, all of one genus
    'eucalypt': 'Eucalyptus', 'white peppermint gum': 'Eucalyptus', 'yellow flowering gum': 'Eucalyptus',
    'silver-leaved stringybark': 'Eucalyptus', 'silver-leafed stringybark': 'Eucalyptus', 'silver leaved stringybark': 'Eucalyptus',
    'sydney apple gum': 'Angophora', 'bloodwood': 'Corymbia', 'ornamental apple': 'Malus', 'privit': 'Ligustrum', 'cypress pine': 'Callitris',
    'cajeput tree': 'Melaleuca', 'red flower paperbark': 'Melaleuca', 'willow sp.': 'Salix', 'lantern banksia': 'Banksia',
    'golden banksia': 'Banksia', 'bristle-tipped oak': 'Quercus', 'upright oak tree': 'Quercus', 'scrub cherry': 'Syzygium',
    'tea tree sp.': 'Leptospermum', 'juniper sp.': 'Juniperus', 'crepe myrtle cultivar': 'Lagerstroemia',
    'white flowering crepe myrtle': 'Lagerstroemia', 'sioux crepe myrtle': 'Lagerstroemia', 'kings park special bottlebrush': 'Callistemon',
    'white bottlebrush': 'Callistemon', 'red-leaved photinia': 'Photinia', 'large-leaved photinia': 'Photinia',
    'red leaf photinia, photinia robusta': 'Photinia', 'variegated pittosporum': 'Pittosporum', 'native pittosporum': 'Pittosporum',
    'small leafed fig': 'Ficus', 'weeping wattle': 'Acacia', 'netbush': 'Calothamnus', 'false cypress': 'Chamaecyparis',
    'varigated pittosporum': 'Pittosporum', 'walnut sp.': 'Juglans',
    # more common names of one species, and spellings run together
    'mealy stringybark': 'Eucalyptus cephalocarpa', 'american elm': 'Ulmus americana', 'scotch elm': 'Ulmus glabra', 'bay': 'Laurus nobilis',
    'purple beech': 'Fagus sylvatica', 'fastigiates english oak': 'Quercus robur', 'nashi': 'Pyrus pyrifolia',
    'radiata pine, monterey pine': 'Pinus radiata', 'queen palm, cocos palm': 'Syagrus romanzoffiana',
    'mediterraneancypress,cupress.empervirens': 'Cupressus sempervirens', 'wallangara white gumwallangara white gum': 'Eucalyptus scoparia',
    'narrow leaved peppermintnarrow leaved pe': 'Eucalyptus radiata',
    # botanical names misspelt where no other spelling here names the genus, so the mending above cannot reach them
    'calodendron capense': 'Calodendrum capense', 'euonomys japonicus': 'Euonymus japonicus', 'euonomys': 'Euonymus',
    'prunus blireiana': 'Prunus x blireana', 'citris sp.': 'Citrus', 'carob ceratonia': 'Ceratonia siliqua', 'symcareia glomulifera': 'Syncarpia glomulifera', 'abies. sp': 'Abies',
    'virgillia capensis': 'Virgilia oroboides',   # Virgilia capensis, which the Atlas takes as a synonym
}


# Common names for the genera whose name in the Atlas is a cultivar's or none at all
COMMON = {'Pyrus': 'Pear', 'Lagerstroemia': 'Crepe Myrtle'}

# Common names for genera that the Atlas and the councils leave without one, chosen by hand as an Australian would name them
# (plane, not sycamore), each with where it came from: GBIF's English names from a source the wiki can carry (CARRIED), or
# the name given here to the species that makes up three quarters of the genus's trees named to species
GENUS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genus-common.csv')
CARRIED = ('Catalogue of Life', 'Integrated Taxonomic Information System (ITIS)', 'GRIN Taxonomy')


def vkey(s):
    """A common name folded for comparison: its letters only, unaccented and in lower case, a plural's ending dropped."""
    s = re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s).casefold())
    s = re.sub(r'(sh|ch|x|ss)es$', r'\1', s)
    return re.sub(r'(?<!s)s$', '', s)


def gbif_gives(name, answer):
    """The sources the wiki can carry (CARRIED) among those that give `name` in English in a GBIF vernacularNames answer
    ('Firewheel Tree' is given where a source gives 'Firewheels')."""
    k = vkey(name); ks = {k, re.sub(r'tree$', '', k)}
    return sorted({r.get('source') for r in answer.get('results', []) if r.get('language') == 'eng' and r.get('source') in CARRIED
                   and vkey(r.get('vernacularName') or '') in ks})


def dominant(counts):
    """The species that makes up three quarters or more of a genus's trees named to species (`counts`, species -> trees),
    at least five of them; else None."""
    tot = sum(counts.values())
    if tot < 5: return None
    s, v = counts.most_common(1)[0]
    return s if v * 4 >= tot * 3 else None


def genus_names(gbif, final, count, path=GENUS_CSV):
    """genus -> common name, from genus-common.csv, each row checked against where it says the name came from: GBIF's
    English names for the genus from the sources it lists, all of them CARRIED; or the species it names, which must make up
    three quarters of the genus's trees named to species here and be given that common name. A row that fails is not used,
    and is said."""
    if not os.path.exists(path): return {}
    sp = collections.defaultdict(collections.Counter); spc = {}
    for k, (rk, n, c, how) in final.items():
        if rk == 'species' and n: sp[n.replace('× ', '').split()[0]][n] += count[k]; spc[n] = c
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        g, c, frm = r['genus'], r['common'], r['from']
        kind, _, what = frm.partition(':')
        if kind == 'GBIF':
            claimed = {x.strip() for x in what.split(';')}
            ok = claimed <= set(CARRIED) and claimed <= set(gbif_gives(c, gbif.ask(f"species/{r['gbif_key']}/vernacularNames", limit=200)))
        else:
            ok = kind == 'species' and dominant(sp[g]) == what.strip() and spc.get(what.strip()) == c
        if ok: out[g] = c
        elif sp[g] or kind == 'GBIF': print('genus-common.csv: not used here:', g, c, frm, flush=True)
    return out


class Atlas:
    """The Atlas's name matching (or, with `base`, GBIF's), cached. Its answers take seconds, so up to three may be awaited
    at once; a new request starts no sooner than 1.05 s after the last one began."""
    def __init__(self, path, base=ALA):
        import requests, threading
        self.path = path; self.base = base; self.c = json.load(open(path)) if os.path.exists(path) else {}; self.n = 0; self.last = 0
        self.lock = threading.Lock(); self.s = requests.Session(); self.s.headers.update(UA)

    def ask(self, what, **q):
        k = what + '?' + '&'.join(f'{a}={b}' for a, b in sorted(q.items()))
        if k in self.c: return self.c[k]
        for t in range(5):
            with self.lock:
                time.sleep(max(0, 1.05 - (time.time() - self.last))); self.last = time.time(); self.n += 1; n = self.n
            try:
                r = self.s.get(self.base + what, params=q, timeout=90)
                if r.status_code == 429: raise IOError('429')
                r.raise_for_status(); d = r.json(); break
            except Exception as e:
                if t == 4: raise
                print('atlas retrying:', e, flush=True); time.sleep(20 * (t + 1))
        self.c[k] = d
        if n % 100 == 0: self.save(); print(n, 'requests', flush=True)
        return d

    def prefetch(self, what, key, names):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as ex: list(ex.map(lambda v: self.ask(what, **{key: v, **({'kingdom': 'Plantae'} if what in ('searchByClassification', 'species/match') else {})}), names))
        self.save()

    def sci(self, name): return self.ask('searchByClassification', scientificName=name, kingdom='Plantae')

    def vern(self, name): return self.ask('searchByVernacularName', vernacularName=name)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump(self.c, open(self.path + '.part', 'w'), indent=0, sort_keys=True); os.replace(self.path + '.part', self.path)


BELOW = {'species', 'subspecies', 'variety', 'form', 'unranked', 'cultivar', 'nothospecies', 'infraspecificname', 'subvariety', 'forma'}


def fold(d):
    """The species an Atlas answer names: its cultivar, subspecies or variety folded away; '×' kept."""
    n = clean(d.get('scientificName'))
    if d.get('rank') in BELOW - {'species', 'unranked', 'cultivar'} and d.get('species'): n = d['species']
    lead = '× ' if re.match(r'^[x×]\s', n) else ''
    b = binomial(n[2:] if lead else n)
    return lead + b if b else n


def mended(s, known):
    """The council's spelling `s` as a query, its genus spelt as the one genus of `known` within a letter or two and with the
    same first letter ('Qurecus coccinea' → 'Quercus coccinea'), or None: if it is no botanical spelling, or its genus is
    known already, or nothing is that close, or two genera are about as close. A name in title case ('Saucer Magnolia',
    'Flinders Range Wattle') is a common name, not a misspelt genus, and is left to the common-name steps."""
    q = binomial(s)
    if not q or re.fullmatch(r"[A-Z][a-z'\-]+( [A-Z][a-z'\-]+)+", clean(s)): return None
    g = q.split()[0]
    if g in known: return None
    near = sorted(((difflib.SequenceMatcher(None, g.lower(), x.lower()).ratio(), x) for x in known if x[0].lower() == g[0].lower()), reverse=True)[:2]
    if near and near[0][0] >= 0.8 and (len(near) < 2 or near[0][0] - near[1][0] >= 0.05): return near[0][1] + q[len(g):]
    return None


def gbif_judge(q, d):
    """(binomial, how, the species it is a synonym of or None) where GBIF's backbone holds `q` as a plant species of the same
    genus, accepted or a synonym, spelt as asked or within a letter or two ('Melaleuca stypheloides' → styphelioides); else
    None. Its 'doubtful' names are refused. The synonym's species is only offered: GBIF's synonymy sends cultivated hybrids
    astray (Prunus × blireana to Prunus bifrons), so main() follows it only to a species the Atlas also holds."""
    if not d or d.get('kingdom') != 'Plantae' or d.get('rank') not in ('SPECIES', 'SUBSPECIES', 'VARIETY', 'FORM'): return None
    if not re.fullmatch(r'ACCEPTED|\w*SYNONYM', d.get('status') or ''): return None
    if (d.get('genus') or '').lower() != q.split()[0].lower(): return None
    b = binomial(d.get('canonicalName') or '')
    if not b or len(b.split()) < 2: return None
    if re.search(r' x ', q, re.I) and not re.search(r' x ', b, re.I): b = f'{b.split()[0]} x {b.split()[-1]}'
    syn = binomial(d.get('species') or '') if 'SYNONYM' in d.get('status') else None
    syn = syn if syn and syn.split()[0] == b.split()[0] and syn.lower() != b.lower() else None
    if d.get('matchType') == 'EXACT': return b, 'gbif exact', syn
    if d.get('matchType') == 'FUZZY' and (d.get('confidence') or 0) >= 90 and difflib.SequenceMatcher(None, q.lower(), b.lower()).ratio() >= 0.85:
        return b, 'gbif fuzzy', syn
    return None


def judge(q, d, atlas):
    """(rank, name, how) from the Atlas's answer `d` to the query `q`, or None if it is not a confident match of a plant."""
    if not d or not d.get('success') or d.get('kingdom') != 'Plantae': return None
    rank, mt, sci = d.get('rank') or '', d.get('matchType') or '', clean(d.get('scientificName'))
    qg = q.split()[0]; ep = q.split()[-1] if len(q.split()) > 1 else ''
    syn = ' synonym' if d.get('synonymType') else ''
    if rank not in BELOW and rank != 'genus': return None
    if mt in ('exactMatch', 'canonicalMatch', 'phraseMatch'):
        return ('genus', sci, f'atlas {mt}{syn}') if rank == 'genus' else ('species', fold(d), f'atlas {mt}{syn}')
    if mt == 'fuzzyMatch':
        r = difflib.SequenceMatcher(None, q.lower(), sci.lower().replace('×', 'x')).ratio()
        same_genus = (d.get('genus') or '').lower() == qg.lower()
        if r >= 0.8 or (same_genus and ep and difflib.SequenceMatcher(None, ep, (d.get('species') or sci).split()[-1].lower()).ratio() >= 0.8):
            return ('genus', sci, f'atlas fuzzyMatch{syn}') if rank == 'genus' else ('species', fold(d), f'atlas fuzzyMatch{syn}')
        if ep:
            g = judge(qg, atlas.sci(qg), atlas)
            if g and g[0] == 'genus': return ('genus', g[1], f'atlas: genus only (the epithet matched {sci} too loosely)')
        return None
    if mt == 'higherMatch' and rank == 'genus':
        if sci.lower() == qg.lower(): return ('genus', sci, 'atlas: genus only (no such species)')
        if d.get('synonymType') and ep:
            # the spelling's genus is a synonym (Cupressocyparis is Cupressus): the epithet under the accepted genus
            for q2 in (f'{sci} x {ep}', f'{sci} {ep}'):
                r = judge(q2, atlas.sci(q2), atlas)
                if r and r[0] == 'species' and 'fuzzy' not in r[2]: return ('species', r[1], f'atlas {r[2].split()[1]} under the accepted genus')
            return ('genus', sci, 'atlas: genus only (its accepted genus)')
    return None


def genus_common(c):
    """A council's common name for a tree it names by genus, made comparable: its cultivar's label and words like 'species'
    left out ("Magnolia 'Inspiration'" is a Magnolia); None where it names nothing, or a hybrid."""
    c = re.sub(r"'[^']*'?", ' ', c)
    if '×' in c or re.search(r'\bx\b', c, re.I): return None
    c = re.sub(r'\b(species|spp?|sp|cv|cultivars?|hybrid)\b\.?', ' ', c, flags=re.I)
    c = re.sub(r'\s+', ' ', c).strip(' ,.-').title()
    if not c or NOT_A_NAME.match(c) or re.fullmatch(r'tba|tbc|unknown', c, re.I): return None
    return c


def spelt_common(s, n, how):
    """The council's spelling, where it is a common name for species n: matched as one, or the part of a field beside the
    botanical name ('Tibetan Cherry, Prunus serrula')."""
    if how.startswith(('by hand', 'atlas vernacularMatch', 'councils pair it so')) and not NOT_A_NAME.match(s):
        return clean(s).title()
    g = n.replace('× ', '').split()[0].casefold()
    parts = [p.strip() for p in re.split(r'[,/]', s)]
    if len(parts) > 1 and any(g in p.casefold() for p in parts):
        rest = [p for p in parts if p and g not in p.casefold() and not NOT_A_NAME.match(p) and re.fullmatch(r"[A-Za-z' \-]+", p)]
        if rest: return rest[0].title()
    return ''


def main(geo):
    from geo import CITY_ID, S, W, N, E
    mod = importlib.import_module(f'cities.{CITY_ID}_trees')
    trees, src, files, drops, total = mod.read(os.path.join(geo, 'misc'), (S, W, N, E))
    sid = [mod.COUNCILS[s][0] for s in src]
    spell = collections.defaultdict(collections.Counter); srcs = collections.defaultdict(set); count = collections.Counter()
    for t, s in zip(trees, sid):
        k = key(t.spelling); spell[k][t.spelling] += 1; srcs[k].add(s); count[k] += 1
    atlas = Atlas(os.path.join(geo, 'names', 'ala.json'))
    res = {}
    print(f'{len(spell)} spellings', flush=True)
    qs = {binomial(spell[k].most_common(1)[0][0]) for k in spell if not NOT_A_NAME.match(spell[k].most_common(1)[0][0])} - {None}
    atlas.prefetch('searchByClassification', 'scientificName', sorted(qs))
    qs = {q.split()[0] for q in qs if len(q.split()) > 1}       # each genus too: judge asks for it, and the common names want it
    atlas.prefetch('searchByClassification', 'scientificName', sorted(qs))
    for n, k in enumerate(sorted(spell, key=lambda k: -count[k])):
        s = spell[k].most_common(1)[0][0]
        if k in HAND: res[k] = ('species' if ' ' in HAND[k] else 'genus', HAND[k], 'by hand, to a species' if ' ' in HAND[k] else 'by hand, to a genus'); continue
        if NOT_A_NAME.match(s): res[k] = ('', '', 'not a plant name'); continue
        q = binomial(s)
        r = judge(q, atlas.sci(q), atlas) if q else None
        if r: res[k] = r

    # a misspelt genus ('Qurecus', 'Jacarandra') sends the Atlas back to the kingdom: mend it to the one genus within a letter
    # or two that the Atlas accepted for another spelling here, and ask again
    known = sorted({n.replace('× ', '').split()[0] for rk, n, how in res.values() if rk})
    mend = {}
    # a common name and a botanical one in one field ('Common Lilly Pilly, Syzygium smithii'): the botanical part
    for k in spell:
        s = spell[k].most_common(1)[0][0]
        if k in res or not re.search(r'[,/]', s): continue
        for part in reversed(re.split(r'[,/]', s)):
            q = binomial(part.strip())
            if q and q.split()[0] in known: mend[k] = (q, None); break
    for k in spell:
        s = spell[k].most_common(1)[0][0]
        if k in res or k in mend or NOT_A_NAME.match(s): continue
        m = mended(s, known)
        if m: mend[k] = (m, binomial(s).split()[0])
    atlas.prefetch('searchByClassification', 'scientificName', sorted({q for q, _ in mend.values()}))
    for k, (q, g) in mend.items():
        r = judge(q, atlas.sci(q), atlas)
        if r: res[k] = (r[0], r[1], r[2] + (f' (genus spelt {g})' if g else ' (the botanical part)'))

    # the Atlas lacks many planted exotics (Zelkova serrata, Acer platanoides) and mends no epithet ('Melaleuca stypheloides'):
    # where it gives the genus only, or nothing, GBIF's backbone is asked how the species is spelt, and the Atlas asked again
    # for that spelling; a species GBIF holds and the Atlas does not keeps the name GBIF spells
    gbif = Atlas(os.path.join(geo, 'names', 'gbif.json'), GBIF); ask = {}
    for k in spell:
        s = spell[k].most_common(1)[0][0]; q = mend[k][0] if k in mend else binomial(s)
        if NOT_A_NAME.match(s) or not q or len(q.split()) < 2: continue
        if k not in res or (res[k][0] == 'genus' and res[k][2].startswith('atlas: genus only')): ask[k] = q
    gbif.prefetch('species/match', 'name', sorted(set(ask.values())))
    found = {k: (q, gbif_judge(q, gbif.ask('species/match', name=q, kingdom='Plantae'))) for k, q in ask.items()}
    found = {k: (q, g) for k, (q, g) in found.items() if g}
    atlas.prefetch('searchByClassification', 'scientificName', sorted({x for q, (b, how, syn) in found.values() for x in (b, syn) if x and x.lower() != q.lower()}))
    for k, (q, (b, how, syn)) in found.items():
        r = judge(b, atlas.sci(b), atlas) if b.lower() != q.lower() else None
        if r and r[0] == 'species': res[k] = (r[0], r[1], f'{r[2]} (spelt as GBIF spells it)'); continue
        r = judge(syn, atlas.sci(syn), atlas) if syn else None
        if r and r[0] == 'species' and 'fuzzy' not in r[2]: res[k] = (r[0], r[1], f'{how}: a synonym in GBIF\'s backbone of {syn}, which the Atlas holds'); continue
        res[k] = ('species', b, f'{how}: in GBIF\'s backbone, not the Atlas')

    atlas.prefetch('searchByVernacularName', 'vernacularName', sorted({clean(spell[k].most_common(1)[0][0]) for k in spell if k not in res}))
    # the councils' own pairs of botanical and common names: a crosswalk for spellings that are common names
    cw = collections.defaultdict(collections.Counter)
    for t in trees:
        r = res.get(key(t.spelling))
        if t.common and r and r[0]: cw[key(t.common)][(r[0], r[1])] += 1
    for k in sorted(spell, key=lambda k: -count[k]):
        if k in res: continue
        s = spell[k].most_common(1)[0][0]; c = cw.get(k, collections.Counter()); tot = sum(c.values())
        sp = collections.Counter({n: v for (rk, n), v in c.items() if rk == 'species'})
        if tot >= 5 and sp and sp.most_common(1)[0][1] / tot >= 0.8:
            n, v = sp.most_common(1)[0]; res[k] = ('species', n, f'councils pair it so ({v} of {tot})'); continue
        d = atlas.vern(clean(s))
        r = judge(clean(d.get('scientificName') or ''), d | {'matchType': 'exactMatch'}, atlas) if d.get('success') else None
        if r: res[k] = (r[0], r[1], 'atlas vernacularMatch'); continue
        gc = collections.Counter()
        for (rk, n), v in c.items(): gc[n.replace('× ', '').split()[0]] += v
        if tot >= 5 and gc.most_common(1)[0][1] / tot >= 0.9:
            g, v = gc.most_common(1)[0]; res[k] = ('genus', g, f'councils pair it with the genus ({v} of {tot})'); continue
        res[k] = ('', '', 'unmatched')
    # the accepted name of each folded species, and its common name
    atlas.prefetch('searchByClassification', 'scientificName', sorted({(n[2:] if n.startswith(('× ', 'x ')) else n).replace('×', 'x') for rk, n, how in res.values() if rk}))
    final = {}
    for k, (rk, n, how) in res.items():
        if not rk: final[k] = ('', '', '', how); continue
        q = n.replace('×', 'x').lstrip('x ').strip() if n.startswith(('×', 'x ')) else n.replace('×', 'x')
        d = atlas.sci(q); r = judge(q, d, atlas)
        if r and r[0] == rk and r[1] != n and 'fuzzy' not in r[2]:
            n = r[1]; q = n.replace('×', 'x').lstrip('x ').strip() if n.startswith(('×', 'x ')) else n.replace('×', 'x'); d = atlas.sci(q)
        r = judge(q, d, atlas)
        if (not r or r[0] != rk) and rk == 'species' and 'gbif' not in how:
            if gbif_judge(q.replace(' × ', ' x '), gbif.ask('species/match', name=q.replace(' × ', ' x '), kingdom='Plantae')): how += ": in GBIF's backbone, not the Atlas"
            else: rk, n, how = 'genus', q.split()[0], how + ' (neither the Atlas nor GBIF holds the species)'; q = n; d = atlas.sci(q); r = judge(q, d, atlas)
        v = clean(d.get('vernacularName') or '') if r and r[0] == rk else ''      # the genus's common name is not the species'
        if re.search(r"'[A-Z]", v) or v.startswith('The '): v = ''                  # a cultivar's label, or "The Quince" for Pyrus
        final[k] = (rk, display(n), COMMON.get(display(n), v), how)
    # the table as it stands: a row the other city's councils share is kept (only its sources grow)
    rows = {}
    if os.path.exists(NAMES_CSV):
        for r in csv.DictReader(open(NAMES_CSV, encoding='utf-8')): rows[key(r['spelling'])] = r
    ours = {c[0] for c in mod.COUNCILS}
    kept = {k for k in final if k in rows and set(rows[k]['sources'].split()) - ours}
    # a name the Atlas spells without the × of a hybrid named elsewhere here or in the table (Platanus hispanica, Prunus
    # blireana) is that hybrid
    hyb = {n.replace('× ', ''): n for n in [f[1] for f in final.values()] + [r['name'] for r in rows.values()] if ' × ' in n}
    final = {k: (f[0], hyb.get(f[1], f[1]), f[2], f[3]) for k, f in final.items()}
    # where the Atlas has no common name for a species, the one the councils give it most often, else the council's spelling
    # where that is itself a common name ('American Elm', 'Nashi', 'Tibetan Cherry, Prunus serrula'); for a genus, which the
    # Atlas often leaves without one (Platanus, Pittosporum), the councils' common name where two in three of the trees they
    # name agree on it ('Sheoak', 'Lilly Pilly'). Then one common name for each accepted name, that of its spelling with the
    # most trees
    cc = collections.defaultdict(collections.Counter); gc = collections.defaultdict(collections.Counter)
    for t in trees:
        f = final.get(key(t.spelling))
        if not (f and f[1] and t.common): continue
        cc[f[1]][t.common.strip().title()] += 1
        if f[0] == 'genus':
            g = genus_common(t.common)
            if g: gc[f[1]][g] += 1
    def councils(rk, n, k):
        if rk == 'species':
            if cc[n]: return cc[n].most_common(1)[0][0]
            return spelt_common(spell[k].most_common(1)[0][0], n, final[k][3])
        if rk == 'genus' and gc[n]:
            by = collections.Counter()
            for g, v in gc[n].items(): by[re.sub(r'[\s\-]+', '', g.casefold())] += v
            top, v = by.most_common(1)[0]
            if v >= 3 and v * 3 >= sum(by.values()) * 2:
                return max((g for g in gc[n] if re.sub(r'[\s\-]+', '', g.casefold()) == top), key=lambda g: gc[n][g])
        return ''
    final = {k: (rk, n, c or councils(rk, n, k), how) for k, (rk, n, c, how) in final.items()}
    final.update({k: (rows[k]['rank'], rows[k]['name'], rows[k]['common'], rows[k]['how']) for k in kept})
    # an accepted name the table already holds keeps its common name there
    one, had = {}, collections.defaultdict(collections.Counter)
    for k, r in rows.items():
        if r['name'] and r['common'] and k not in final: had[r['name']][r['common']] += 1
    for k in kept:
        if rows[k]['name'] and rows[k]['common']: had[rows[k]['name']][rows[k]['common']] += 1
    for n, c in had.items(): one[n] = sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0]
    for k in sorted(final, key=lambda k: (-count[k], k)):
        if final[k][1] and final[k][2]: one.setdefault(final[k][1], final[k][2])
    final = {k: (rk, n, c if k in kept else one.get(n, c), how) for k, (rk, n, c, how) in final.items()}
    # a genus still without one: genus-common.csv's name, where its source bears it out
    gn = genus_names(gbif, final, count)
    final = {k: (rk, n, c or (gn.get(n, '') if rk == 'genus' and k not in kept else ''), how) for k, (rk, n, c, how) in final.items()}
    atlas.save(); gbif.save()
    for k, (rk, n, c, how) in final.items():
        old = rows.get(k, {}).get('sources', '').split()
        if k in kept or rows.get(k, {}).get('how', '').startswith('edited'):    # shared, or corrected by hand: kept as it stands
            rows[k]['sources'] = ' '.join(sorted(set(old) | srcs[k])); continue
        rows[k] = dict(spelling=spell[k].most_common(1)[0][0], name=n, common=c, rank=rk, how=how,
                       sources=' '.join(sorted(set(old) | srcs[k])))
    with open(NAMES_CSV + '.part', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, NAMES_COLUMNS, extrasaction='ignore', lineterminator='\n'); w.writeheader()
        for k in sorted(rows, key=lambda k: (rows[k]['spelling'].casefold(), rows[k]['spelling'])): w.writerow(rows[k])
    os.replace(NAMES_CSV + '.part', NAMES_CSV)
    trees_by = collections.Counter()
    for k, (rk, n, c, how) in final.items(): trees_by[rk or 'none'] += count[k]
    print('requests', atlas.n, 'spellings', len(final), 'trees by rank', dict(trees_by))
    un = sorted(((count[k], spell[k].most_common(1)[0][0], ' '.join(sorted(srcs[k]))) for k, f in final.items() if f[3] == 'unmatched'), reverse=True)
    print('unmatched', len(un), 'spellings,', sum(u[0] for u in un), 'trees')
    for u in un[:60]: print('  ', u)


if __name__ == '__main__':
    main(sys.argv[1])
