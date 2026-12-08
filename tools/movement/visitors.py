"""The places visitors go and how many go to each a year (the orchestrator's decision 8 of 8 December 2026), written to
shared/movement/<city>/visitors.json for the model's walk.visitors, which stands at its laid level.

The places are those the trip ends count (endslib/osm.py, VISIT): OpenStreetMap's attractions, museums, galleries, zoos,
aquariums, theme parks and viewpoints, nodes and areas, each at its point, read again from the bake's extract for the
Wikidata item each names (the tag wikidata); with them S's grounds and venues (stations.json, venues), each of which
carries a Wikidata item, when that item gives a count. A shop is not a place visitors go (the review of 8 December 2026):
a place tagged as a shop is left out, and so is an aquarium that names no Wikidata item, for OpenStreetMap's other
aquariums in both cities are shops that sell fish (Coburg Aquarium, All Fish 2U Aquarium), a second point of a public
aquarium, or a part of a zoo counted as the zoo.

How many go to each a year, the first that holds:
1. an open government count the registry records: the State's cultural institutions' onsite visits (data.nsw.gov.au,
   Creative Commons Attribution, the trip ends' visits.json), at the four with one site, placed by the trip ends at OpenStreetMap's place of that
   name; except where the State's row counts a place's ticket holders and Wikidata counts its visitors, when the walk
   wants the visitors (TICKETED: the Opera House, whose row counts its performances, tours and Badu Gili, against
   Wikidata's 10.9 million to the site from its annual report);
2. Wikidata's visitors per year (P1174, CC0) on the place's item: the statement of the latest date (point in time, end
   or start) in a year when the place was open (CLOSED: 2020 and 2021, when the States' public health orders closed
   Melbourne's and Sydney's galleries and museums for months, so that the National Gallery of Victoria's 801,699 in 2021
   gives way to its 3,033,134 in 2019), a preferred one before a normal one at the same date, then an undated one, a
   year of closure's only where the item has no other, a deprecated one never;
3. none: the model gives the place its kind's default, a guess in parameters.json (model.visitorsByKind). A venue
   without a count is left out: a ground's crowd comes on the days of its events, and its capacity is not a count.

Run: python tools/movement/visitors.py CITY. It reads the extract and asks Wikidata's public query service once for every
item, under a generic user agent; nothing about the user is sent.
"""
import argparse, datetime, json, os, re, sys, time, urllib.parse, urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endslib.grid import Grid, ROOT
from endslib.osm import VISIT

WDQS = 'https://query.wikidata.org/sparql'
AGENT = 'living-cities-movement-model/1.0 (open data; python urllib)'
NSW_MATCH_M = 300          # an institution's count attaches to OpenStreetMap's place of the same name within this distance
CLOSED = ('2020', '2021')  # the years the States' public health orders closed galleries and museums for months
TICKETED = {'Sydney Opera House': "the State's row counts its ticketed performances, tours and Badu Gili, not the people on its steps and forecourt"}


def kind(t):
    """The kind of place visitors go a place's OpenStreetMap tags make it (VISIT), or None: a place tagged as a shop draws as
    a shop, and an aquarium that names no Wikidata item is a shop that sells fish."""
    tour = t.get('tourism')
    if tour not in VISIT or 'shop' in t: return None
    if tour == 'aquarium' and not re.fullmatch(r'Q\d+', t.get('wikidata', '')): return None
    return tour


def take_state(p, entry, site):
    """A place given the State's count of its visits (`entry`): the State's count stands first, Wikidata's kept beside it;
    where the State's row counts ticket holders (TICKETED: the Opera House) and Wikidata gives the visitors, the walk takes
    the visitors and keeps the State's count beside them. Returns the place."""
    if site in TICKETED and p.get('src') == 'wikidata':          # the walk wants the visitors, not the ticket holders
        p['ticketed'] = entry | {'why': TICKETED[site]}; return p
    if p.get('src') == 'wikidata': p['wikidataVisitors'] = {'visitors': p['visitors'], 'year': p['year']}
    p |= entry
    return p


def places(city, pbf):
    """OpenStreetMap's places visitors go, as endslib/osm.py keeps them (nodes, and areas at a point within them), with the
    Wikidata item each names: [{ref, name, kind, lat, lon, wikidata}]."""
    import osmium, shapely
    from shapely import wkb
    g = Grid(city); S, W, N, E = g.f['bounds']; pad = 0.005
    def inb(lon, lat): return W - pad < lon < E + pad and S - pad < lat < N + pad
    fab = osmium.geom.WKBFactory(); out = []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas().with_filter(osmium.filter.KeyFilter('tourism')):
        t = o.tags; tour = kind(t)
        if tour is None: continue
        if o.is_node():
            lon, lat = o.location.lon, o.location.lat; ref = 'n%d' % o.id
        elif o.is_area():
            try: p = wkb.loads(fab.create_multipolygon(o), hex=True).representative_point()
            except Exception: continue
            lon, lat = p.x, p.y; ref = ('w%d' if o.from_way() else 'r%d') % o.orig_id()
        else: continue
        if not inb(lon, lat): continue
        q = t.get('wikidata', '')
        out.append({'ref': ref, 'name': t.get('name', ''), 'kind': tour, 'lat': round(lat, 6), 'lon': round(lon, 6),
                    **({'wikidata': q} if re.fullmatch(r'Q\d+', q) else {})})
    return out


def wikidata_visitors(qids):
    """{qid: (visitors a year, year, statement rank)} from Wikidata's P1174, one query for every item."""
    if not qids: return {}
    q = ('SELECT ?item ?v ?t ?rank WHERE { VALUES ?item { ' + ' '.join('wd:' + x for x in sorted(qids)) + ' } '
         '?item p:P1174 ?st . ?st ps:P1174 ?v ; wikibase:rank ?rank . FILTER(?rank != wikibase:DeprecatedRank) '
         'OPTIONAL { ?st pq:P585 ?t0 } OPTIONAL { ?st pq:P582 ?t1 } OPTIONAL { ?st pq:P580 ?t2 } BIND(COALESCE(?t0, ?t1, ?t2) AS ?t) }')
    req = urllib.request.Request(WDQS, data=urllib.parse.urlencode({'query': q}).encode(), headers={
        'User-Agent': AGENT, 'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=120) as r: res = json.load(r)
    return latest(res['results']['bindings'])


def latest(bindings):
    """Each item's statement of the latest date in a year the place was open, a preferred one before a normal one at the
    same date; then an undated statement; a statement dated in a year of closure (CLOSED) only where the item has no other:
    {qid: (visitors a year, year or None, rank)}."""
    best = {}
    for b in bindings:
        qid = b['item']['value'].rsplit('/', 1)[1]; v = float(b['v']['value'])
        t = b.get('t', {}).get('value', '')[:10]; pref = b['rank']['value'].endswith('PreferredRank')
        key = (t[:4] not in CLOSED, t, pref)
        if qid not in best or key > best[qid][0]: best[qid] = (key, v, t[:4] or None, 'preferred' if pref else 'normal')
    return {q: (v, y, rk) for q, (_, v, y, rk) in best.items()}


def build(city, pbf=None, fetch=wikidata_visitors):
    pbf = pbf or os.path.join(ROOT, '.geo', city, 'osm', 'city.osm.pbf')
    t0 = time.time(); P = places(city, pbf)
    print(f'{city}: {len(P)} places visitors go read in {time.time() - t0:.0f} s, {sum("wikidata" in p for p in P)} naming a Wikidata item', file=sys.stderr)
    with open(os.path.join(ROOT, 'shared', 'movement', city, 'stations.json'), encoding='utf-8') as f: venues = json.load(f).get('venues') or []
    by_ref = {p['ref']: p for p in P}
    vq = {}
    for v in venues:
        if v.get('osm') in by_ref and 'wikidata' not in by_ref[v['osm']]: by_ref[v['osm']]['wikidata'] = v['id']
        elif v.get('osm') not in by_ref: vq[v['id']] = v
    qids = {p['wikidata'] for p in P if 'wikidata' in p} | set(vq)
    W = fetch(qids)
    print(f'{city}: Wikidata gives visitors a year for {len(W)} of {len(qids)} items', file=sys.stderr)
    for p in P:
        if p.get('wikidata') in W:
            v, y, rk = W[p['wikidata']]; p |= {'visitors': round(v), 'year': y, 'src': 'wikidata'}
    for qid, v in vq.items():
        if qid in W:
            n, y, rk = W[qid]
            P.append({'ref': v.get('osm'), 'name': v['name'], 'kind': 'venue:' + v['kind'], 'lat': v['lat'], 'lon': v['lon'], 'wikidata': qid,
                      'visitors': round(n), 'year': y, 'src': 'wikidata'})
    # the State's counts, where the trip ends placed one: at OpenStreetMap's place of that name nearby, or a place of its own
    nsw = os.path.join(ROOT, '.geo', city, 'movement', 'visits.json')
    if os.path.exists(nsw):
        g = Grid(city)
        with open(nsw, encoding='utf-8') as f: V = json.load(f)
        for e in V['places']:
            lon, lat = (float(x) for x in g.inv(e['x'], e['n']))
            near = [p for p in P if p['name'] == e['site'] and np.hypot(*np.subtract(g.fwd(p['lon'], p['lat']), (e['x'], e['n']))) < NSW_MATCH_M]
            entry = {'visitors': round(e['visits']), 'year': e['year'], 'src': 'nsw_visits'}
            if near:
                for p in near[1:]: P.remove(p)          # one count, one place
                take_state(near[0], entry, e['site'])
            else:
                P.append({'ref': None, 'name': e['site'], 'kind': 'institution', 'lat': round(lat, 6), 'lon': round(lon, 6)} | entry)
    P.sort(key=lambda p: (-(p.get('visitors') or 0), p['name'], p['ref'] or ''))
    today = datetime.date.today().isoformat()
    out = {
        'about': 'The places visitors go and how many go to each a year, for the model\'s walks between them (walk.visitors). The places are '
                 'OpenStreetMap\'s attractions, museums, galleries, zoos, aquariums, theme parks and viewpoints, as the trip ends count them, '
                 'and S\'s grounds and venues where Wikidata gives a count; a place tagged as a shop, and an aquarium naming no Wikidata item '
                 '(a shop that sells fish), are left out. A count is the State\'s published onsite visits where the registry records one, '
                 'except where that counts ticket holders and Wikidata counts the visitors to the place (the Opera House); else Wikidata\'s '
                 'visitors per year (P1174), its latest statement in a year the place was open (2020 and 2021 only where it gives no other); '
                 'a place without either takes its kind\'s default in the model, a guess (parameters.json, model.visitorsByKind).',
        'city': city, 'asof': today,
        'shape': {'places[]': 'ref (OpenStreetMap: n node, w way, r relation; null for a place the State\'s table placed alone), name, kind (OpenStreetMap\'s tourism, venue:<kind> for S\'s venues, institution), lat, lon, wikidata (the item it names), visitors (a year), year, src (nsw_visits or wikidata), wikidataVisitors (Wikidata\'s, where the State\'s count was taken before it), ticketed (the State\'s count of ticket holders, where Wikidata\'s of visitors was taken before it, and why)'},
        'sources': {'osm': {'name': 'OpenStreetMap, the bake\'s extract', 'licence': 'ODbL 1.0', 'url': 'https://www.openstreetmap.org/copyright'},
                    'wikidata': {'name': 'Wikidata, visitors per year (P1174)', 'licence': 'CC0 1.0', 'url': 'https://www.wikidata.org/wiki/Property:P1174', 'retrieved': today},
                    **({'nsw_visits': {'name': 'Annual Visitation (DCITHS Cultural Institutions), Department of Creative Industries, Tourism, Hospitality and Sport (Data.NSW), its file Annual Visitation DCITHS Cultural Institutions.xlsx: onsite visits as each institution\'s annual report gives them, 2024-25',
                                       'licence': 'Creative Commons Attribution, as the dataset page states it (no version given); attribute NSW Government',
                                       'url': 'https://data.nsw.gov.au/data/dataset/59ca6acc-8b14-4e53-a7d1-a82af31af27f'}} if os.path.exists(nsw) else {}),
                    'venues': {'name': 'S\'s grounds and venues (shared/movement/' + city + '/stations.json), their Wikidata items', 'licence': 'CC0 1.0'}},
        'places': P,
    }
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('city'); ap.add_argument('--pbf')
    a = ap.parse_args()
    out = build(a.city, a.pbf)
    from ends import write_lines
    write_lines(os.path.join(ROOT, 'shared', 'movement', a.city, 'visitors.json'), out)
    n = sum('visitors' in p for p in out['places'])
    print(f'{a.city}: {len(out["places"])} places, {n} with a count', file=sys.stderr)


if __name__ == '__main__':
    main()
