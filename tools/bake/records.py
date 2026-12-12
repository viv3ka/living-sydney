"""Geowiki records: one edit to a junction, as the wiki stores it (docs/geowiki-tool/RECORDS.md).

A record is a small JSON object. This module reads, checks, names and stores records; layered.py lays them on the bake.
Standard library only, so the server's tests and the bake's tests can both run it. The server has the same rules in
TypeScript (server/src/geowiki/records.ts); tests/fixtures/records/ holds cases both must agree on, ids included.
"""
import hashlib, json, math, os, re, tempfile

KINDS = ('correction', 'proposal')
FIELDS = {'city', 'base', 'kind', 'junction', 'set', 'source', 'title', 'why', 'author', 'licence', 'id', 'posted'}
STORED = ('id', 'posted')      # added by the store, not part of what a record says, so not part of its id
ARM = r'[a-z]{1,3}[0-9]?'      # a compass point (n, nne, ...), with a digit where two arms leave the same way
KEY = re.compile(rf'^(?:(?P<arm>{ARM})\.(?P<p>bearing|left|right|at|length)'
                 rf'|(?P<a>{ARM})-(?P<b>{ARM})\.radius'
                 rf'|(?P<iarm>{ARM})\.island(?P<k>[1-9])\.(?P<ip>from|to|width|offset))$')
# the range each parameter may take, in metres or degrees
RANGE = {'bearing': (0, 360), 'left': (0.5, 30), 'right': (0.5, 30), 'at': (-100, 100), 'length': (1, 500), 'radius': (0, 100),
         'from': (-200, 200), 'to': (-200, 200), 'width': (0.2, 20), 'offset': (-20, 20)}
LICENCE = re.compile(r'^(CC0 1\.0|CC BY [1-4]\.0|CC BY-SA [1-4]\.0|own)$')
POINTS = ('n', 'nne', 'ne', 'ene', 'e', 'ese', 'se', 'sse', 's', 'ssw', 'sw', 'wsw', 'w', 'wnw', 'nw', 'nnw')


def _num(v):
    """A number as JavaScript's JSON.stringify writes it, for the numbers a record may hold (checked by problems)."""
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, int): return str(v)
    if float(v).is_integer(): return str(int(v))
    return repr(float(v))


def canonical(x):
    """The bytes a record's id is the hash of: keys sorted, no spaces, numbers as JavaScript writes them, text unescaped."""
    if isinstance(x, dict): return '{' + ','.join(json.dumps(k, ensure_ascii=False) + ':' + canonical(x[k]) for k in sorted(x)) + '}'
    if isinstance(x, (list, tuple)): return '[' + ','.join(canonical(v) for v in x) + ']'
    if isinstance(x, (int, float)) and not isinstance(x, bool): return _num(x)
    return json.dumps(x, ensure_ascii=False)


def record_id(rec):
    """Twelve hex digits of the SHA-256 of what the record says (not when it was posted)."""
    return hashlib.sha256(canonical({k: v for k, v in rec.items() if k not in STORED}).encode()).hexdigest()[:12]


def bake_id(base, records):
    """An alternative bake's id: ten hex digits from its base pin and its records' ids, in the order they are laid."""
    return hashlib.sha256('\n'.join([base] + [r['id'] for r in records]).encode()).hexdigest()[:10]


def order(records):
    """The order records are laid: corrections first, as they were posted, then proposals as given."""
    c = sorted((r for r in records if r['kind'] == 'correction'), key=lambda r: (r.get('posted', ''), r['id']))
    return c + [r for r in records if r['kind'] == 'proposal']


def _text(v, lo, hi): return isinstance(v, str) and lo <= len(v.strip()) and len(v) <= hi


def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and (v == 0 or 1e-4 <= abs(v) < 1e6)


def problems(rec, city=None):
    """What is wrong with a record, as sentences; [] if nothing. city: the city it must be for."""
    if not isinstance(rec, dict): return ['a record is a JSON object']
    out = [f'unknown field "{k}"' for k in sorted(rec) if k not in FIELDS]
    if not (isinstance(rec.get('city'), str) and re.match(r'^[a-z][a-z0-9-]{0,31}$', rec['city'])): out.append('city: a city id such as "sydney"')
    elif city and rec['city'] != city: out.append(f'city: this is {city}, not {rec["city"]}')
    if not (isinstance(rec.get('base'), str) and re.match(r'^[0-9a-f]{10}$', rec['base'])): out.append('base: the pin of the bake the record was made on, ten hex digits')
    if rec.get('kind') not in KINDS: out.append('kind: "correction" or "proposal"')
    j = rec.get('junction')
    arms = {}
    if not isinstance(j, dict): out.append('junction: {name, at, arms}')
    else:
        out += [f'junction: unknown field "{k}"' for k in sorted(j) if k not in ('name', 'at', 'osm', 'arms')]
        if not _text(j.get('name'), 1, 200): out.append('junction.name: the junction\'s name, as people know it')
        at = j.get('at')
        if not (isinstance(at, list) and len(at) == 2 and all(_finite(v) for v in at) and -180 <= at[0] <= 180 and -90 <= at[1] <= 90):
            out.append('junction.at: [longitude, latitude] of the junction\'s node')
        osm = j.get('osm', {})
        if not (isinstance(osm, dict) and set(osm) <= {'node', 'ways'} and (osm.get('node') is None or (isinstance(osm['node'], int) and osm['node'] > 0))
                and all(isinstance(w, int) and w > 0 for w in osm.get('ways', []))):
            out.append('junction.osm: {node: an OpenStreetMap node id, ways: [way ids]}')
        arms = j.get('arms')
        if not (isinstance(arms, dict) and arms and all(re.match(f'^{ARM}$', k) for k in arms)
                and all(isinstance(a, dict) and set(a) == {'street', 'bearing'} and _text(a['street'], 1, 200) and _finite(a['bearing']) and 0 <= a['bearing'] <= 360 for a in arms.values())):
            out.append('junction.arms: {id: {street, bearing}} for each arm the record names'); arms = {}
    s = rec.get('set')
    if not (isinstance(s, dict) and 1 <= len(s) <= 200): out.append('set: {parameter: value}, at least one')
    else:
        for k, v in s.items():
            m = KEY.match(k) if isinstance(k, str) else None
            if not m: out.append(f'set: "{k}" is not a parameter'); continue
            p = m['p'] or m['ip'] or 'radius'
            named = [a for a in (m['arm'], m['a'], m['b'], m['iarm']) if a]
            if arms and any(a not in arms for a in named): out.append(f'set: "{k}" names an arm that junction.arms does not')
            if m['a'] and m['a'] == m['b']: out.append(f'set: "{k}" is a corner between an arm and itself')
            lo, hi = RANGE[p]
            if not (_finite(v) and lo <= v <= hi): out.append(f'set: "{k}" must be a number from {lo} to {hi}')
    if rec.get('kind') == 'correction':
        src = rec.get('source')
        if not (isinstance(src, dict) and set(src) <= {'what', 'licence', 'attribution', 'url'} and _text(src.get('what'), 3, 300)):
            out.append('source: {what, licence}: what the correction was measured on')
        elif not (isinstance(src.get('licence'), str) and LICENCE.match(src['licence'])):
            out.append('source.licence: CC0 1.0, CC BY or CC BY-SA (any version), or "own" for the author\'s own measurement')
        elif src.get('url') is not None and not (isinstance(src['url'], str) and src['url'].startswith('https://') and len(src['url']) <= 500):
            out.append('source.url: an https address')
        elif src.get('attribution') is not None and not _text(src['attribution'], 1, 300): out.append('source.attribution: text')
        if 'title' in rec or 'why' in rec: out.append('a correction has a source, not a title or a reason')
    if rec.get('kind') == 'proposal':
        if not _text(rec.get('title'), 3, 120): out.append('title: what the proposal is, in a few words')
        if not _text(rec.get('why'), 3, 4000): out.append('why: the reason for it')
        if 'source' in rec: out.append('a proposal has a title and a reason, not a source')
    if rec.get('author') is not None and not _text(rec['author'], 1, 200): out.append('author: text')
    if 'licence' in rec and rec['licence'] is not None and not _text(rec['licence'], 1, 100): out.append('licence: text, or null')
    if 'id' in rec and rec['id'] != record_id(rec): out.append('id: not this record\'s id')
    return out


class Store:
    """Records as files: <root>/<city>/<id>.json, one record each, never changed once written."""

    def __init__(s, root): s.root = root

    def path(s, city, rid): return os.path.join(s.root, city, rid + '.json')

    def get(s, city, rid):
        if not re.match(r'^[0-9a-f]{12}$', rid): return None
        try:
            with open(s.path(city, rid), encoding='utf-8') as f: return json.load(f)
        except FileNotFoundError: return None

    def list(s, city):
        d = os.path.join(s.root, city)
        if not os.path.isdir(d): return []
        out = []
        for n in sorted(os.listdir(d)):
            if re.match(r'^[0-9a-f]{12}\.json$', n):
                with open(os.path.join(d, n), encoding='utf-8') as f: out.append(json.load(f))
        return sorted(out, key=lambda r: (r.get('posted', ''), r['id']))

    def post(s, rec, city, posted):
        """Check a record and keep it. Returns (record as kept, problems): the same record posted twice is kept once."""
        rec = {k: v for k, v in rec.items() if k not in STORED}
        bad = problems(rec, city)
        if bad: return None, bad
        rid = record_id(rec); old = s.get(city, rid)
        if old: return old, []
        rec = {**rec, 'id': rid, 'posted': posted}
        d = os.path.join(s.root, city); os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d, suffix='.part')
        with os.fdopen(fd, 'w', encoding='utf-8') as f: json.dump(rec, f, ensure_ascii=False, indent=1); f.write('\n')
        os.replace(tmp, s.path(city, rid))
        return rec, []


def for_bake(path=None):
    """The records a bake lays, in order, from the file LIVING_RECORDS names (overlay.py writes it); [] when unset."""
    path = path if path is not None else os.environ.get('LIVING_RECORDS')
    if not path: return []
    with open(path, encoding='utf-8') as f: return json.load(f)
