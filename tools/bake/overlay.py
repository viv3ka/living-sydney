"""Make an alternative bake of a city: a baked city (the base) with geowiki records laid on it (docs/geowiki-tool/RECORDS.md).

  CITY=sydney python tools/bake/overlay.py GEO BASE RECORDS OUT [--traces DIR] [--check] ID [ID ...]

GEO is the bake's inputs (.geo/<city>), BASE the baked city the overlay goes over (web/public/<city>/city), RECORDS the
folder of records (data/<city>/records, whose <city>/<id>.json are read), OUT the folder the overlay is written in
(web/public/<city>/bakes). The records are laid in order: corrections as they were posted, then proposals as given.

Only the ground tiles the records' junctions reach are baked again, and of them only those that come out different from
the base's are kept. OUT/<bake id>/ then holds
  manifest.json    the bake: its id, base pin, records (what became of each) and tiles
  meta.json        the base's, with `bake` added: what the viewer reads first
  g/{x}_{y}.bin.gz the changed ground tiles; the server serves the base's for every other file

--check bakes the same tiles again without the records and says whether they match the base's: if they do not, the code or
the inputs here are not what made the base, and the overlay would carry that difference too. --traces DIR reads measured
junctions from DIR instead of tools/bake/traces/<city>.

The bake itself runs in a child process (it loads the whole city, about a minute), once for the records and once more for
--check.
"""
import argparse, json, os, runpy, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import records as R


def bake_tiles(geo, work, tiles=None):
    """In the child: load bake.py (which lays LIVING_RECORDS), bake the ground tiles the records touch, or `tiles`, into
    work/g, and write work/report.json."""
    import codec, layered
    sys.argv = [os.path.join(HERE, 'bake.py'), geo, work]
    B = runpy.run_path(sys.argv[0])
    rep = B['RECORDED']
    if tiles is None:
        live = [r['region'] for r in rep if r['status'] in ('here', 'moved') and 'region' in r]
        tiles = sorted({t for g in live for t in layered.tiles(g, B['TILE'])})
    made = []
    for tx, ty in tiles:
        if B['ground_tile'](tx, ty) is None: continue
        f = f'{work}/g/{tx}_{ty}.bin.gz'; codec.convert(f); made.append([tx, ty])
    for r in rep: r.pop('region', None)
    with open(f'{work}/report.json', 'w', encoding='utf-8') as f: json.dump({'records': rep, 'tiles': tiles, 'made': made}, f, ensure_ascii=False, indent=1)


def child(geo, work, records_file, traces, tiles=None):
    env = {**os.environ, 'LIVING_RECORDS': records_file or ''}
    if traces: env['LIVING_TRACES'] = traces
    cmd = [sys.executable, __file__, '--child', geo, work] + (['--tiles', json.dumps(tiles)] if tiles is not None else [])
    subprocess.run(cmd, env=env, check=True)
    with open(f'{work}/report.json', encoding='utf-8') as f: return json.load(f)


def same(a, b):
    from compare_city import same_tile
    with open(a, 'rb') as fa, open(b, 'rb') as fb: x, y = fa.read(), fb.read()
    return x == y or same_tile(x, y) == ''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('geo'); ap.add_argument('base'); ap.add_argument('records'); ap.add_argument('out'); ap.add_argument('ids', nargs='+')
    ap.add_argument('--traces'); ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    import geo as G
    city = G.CITY_ID
    with open(os.path.join(a.base, 'meta.json'), encoding='utf-8') as f: meta = json.load(f)
    pin = meta['v']
    store = R.Store(a.records); recs = []
    for i in a.ids:
        r = store.get(city, i)
        if r is None: sys.exit(f'no record {i} for {city} in {a.records}')
        bad = R.problems(r, city)
        if bad: sys.exit(f'record {i}: ' + '; '.join(bad))
        recs.append(r)
    recs = R.order(recs); bid = R.bake_id(pin, recs)
    work = os.path.join(a.out, f'.{bid}.part'); shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    rf = os.path.join(work, 'records.json')
    with open(rf, 'w', encoding='utf-8') as f: json.dump(recs, f, ensure_ascii=False)
    t0 = time.time(); print(f'bake {bid}: {pin} and {len(recs)} records', flush=True)
    rep = child(a.geo, work, rf, a.traces)
    check = None
    if a.check:
        plain = os.path.join(work, 'plain'); os.makedirs(plain)
        child(a.geo, plain, None, a.traces, rep['tiles'])
        check = {f'{tx}_{ty}': same(f'{plain}/g/{tx}_{ty}.bin.gz', f'{a.base}/g/{tx}_{ty}.bin.gz') for tx, ty in rep['made'] if os.path.exists(f'{a.base}/g/{tx}_{ty}.bin.gz')}
    changed = [t for t in rep['made'] if not (os.path.exists(f'{a.base}/g/{t[0]}_{t[1]}.bin.gz') and same(f'{work}/g/{t[0]}_{t[1]}.bin.gz', f'{a.base}/g/{t[0]}_{t[1]}.bin.gz'))]
    dest = os.path.join(a.out, bid); shutil.rmtree(dest, ignore_errors=True); os.makedirs(f'{dest}/g')
    for tx, ty in changed: shutil.copy(f'{work}/g/{tx}_{ty}.bin.gz', f'{dest}/g/{tx}_{ty}.bin.gz')
    by = {r['id']: r for r in recs}
    man = {'bake': bid, 'city': city, 'base': pin, 'made': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           'records': [{**e, 'title': by[e['id']].get('title'), 'made on': by[e['id']]['base']} for e in rep['records']],
           'baked': rep['tiles'], 'tiles': {'g': sorted(changed)}}
    if check is not None: man['check'] = check
    # the manifest last: the server serves a bake once it has one
    with open(f'{dest}/meta.json', 'w', encoding='utf-8') as f:
        json.dump({**meta, 'bake': {'id': bid, 'base': pin, 'records': [r['id'] for r in recs], 'titles': [r['title'] for r in recs if r['kind'] == 'proposal'], 'tiles': {'g': sorted(changed)}}}, f, separators=(',', ':'))
    with open(f'{dest}/manifest.json', 'w', encoding='utf-8') as f: json.dump(man, f, ensure_ascii=False, indent=1)
    shutil.rmtree(work)
    print(json.dumps({k: man[k] for k in ('bake', 'base', 'baked', 'tiles')} | ({'check': check} if check is not None else {})))
    for e in man['records']: print(' ', e['id'], e['kind'], e['status'], e.get('why', ''))
    print(f'{dest} in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--child']:
        geo, work = sys.argv[2], sys.argv[3]
        tiles = json.loads(sys.argv[5]) if sys.argv[4:5] == ['--tiles'] else None
        bake_tiles(geo, work, [tuple(t) for t in tiles] if tiles is not None else None)
    else: main()
