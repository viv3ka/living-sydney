#!/usr/bin/env python3
"""Our own copies of the published files the city is built from, to stand in for a site that is down.

  python3 tools/archive.py status            what is kept, from when, and what is not kept yet
  python3 tools/archive.py fill [--refresh]  fetch every file not kept yet (--refresh: every file again)
  python3 tools/archive.py adopt DIR...      keep the files already downloaded under DIR (a checkout's .geo, say)

The builders (tools/bake/inputs.py, tools/movement/holidays.py) call download(): it fetches the file and keeps a copy, and if the
fetch fails it uses the copy and says how old it is. A working site is always preferred. KNOWN lists the files `fill` fetches
ahead of need. OpenStreetMap, elevation and Overture are not kept: they are large.

The archive is .geo/archive in the main checkout, one for all its worktrees, or LIVING_ARCHIVE. Each file is kept with its
address, date, size and SHA-256, and a copy that no longer matches its SHA-256 is not used. Stdlib only.
"""
import datetime, hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.request
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'open-data-client/1.0'}


def root():
    if os.environ.get('LIVING_ARCHIVE'): return os.path.abspath(os.environ['LIVING_ARCHIVE'])
    home = os.path.dirname(HERE)
    try:
        git = subprocess.run(['git', '-C', HERE, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                             capture_output=True, text=True, check=True).stdout.strip()
        if os.path.basename(git) == '.git': home = os.path.dirname(git)
    except (OSError, subprocess.CalledProcessError): pass     # no git here: this checkout's own
    return os.path.join(home, '.geo', 'archive')


def _base(url): return os.path.join(root(), hashlib.sha256(url.encode()).hexdigest()[:20])


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def _utc(t): return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def check(url, path):
    """Raise if the file cannot be what the address names: empty, or a web page (a maintenance notice) for a data file."""
    with open(path, 'rb') as f: head = f.read(400).lstrip(b'\xef\xbb\xbf \r\n\t').lower()
    if not head: raise ValueError(f'{url}: empty answer')
    if urlsplit(url).path.lower().endswith(('.csv', '.json', '.geojson', '.zip')) and head.startswith((b'<!doctype html', b'<html')):
        raise ValueError(f'{url}: a web page, not the file')


def keep(url, path, fetched=None):
    """Keep a copy of the file at `path` as what `url` gave."""
    check(url, path)
    base = _base(url); os.makedirs(root(), exist_ok=True)
    fd, part = tempfile.mkstemp(dir=root(), suffix='.part'); os.close(fd)
    try:
        shutil.copyfile(path, part)
        rec = dict(url=url, fetched=_utc(fetched or os.path.getmtime(path)), bytes=os.path.getsize(part), sha256=_sha(part))
        os.replace(part, base)
        with open(part, 'w') as f: json.dump(rec, f, indent=1)
        os.replace(part, base + '.json')
    finally:
        if os.path.exists(part): os.remove(part)
    return rec


def find(url):
    """The kept copy's record, with its `path`, or None if there is none that is whole."""
    base = _base(url)
    try:
        with open(base + '.json') as f: rec = json.load(f)
        if rec['url'] != url or _sha(base) != rec['sha256']: raise ValueError('it does not match its SHA-256')
    except FileNotFoundError: return None
    except (OSError, ValueError, KeyError) as e:
        print(f'archive: the copy of {url} cannot be used: {e}', file=sys.stderr); return None
    return {**rec, 'path': base}


def _fetch(url, part):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(part, 'wb') as f:
        shutil.copyfileobj(r, f, 1 << 20)


def download(url, path, fetch=None):
    """Put what `url` gives at `path`, by fetch(part) if given, and keep a copy. If that fails, put the kept copy there; with
    none, the failure is raised."""
    path = str(path); part = path + '.part'
    try:
        fetch(part) if fetch else _fetch(url, part)
        check(url, part)
    except Exception as e:  # noqa: BLE001  whatever went wrong, the copy is the answer if there is one
        if os.path.exists(part): os.remove(part)
        rec = find(url)
        if not rec: raise
        print(f'archive: {url} failed ({e}); using the copy of {rec["fetched"][:10]}', file=sys.stderr)
        shutil.copyfile(rec['path'], part); os.replace(part, path)
        return
    os.replace(part, path)
    try: keep(url, path)
    except OSError as e: print(f'archive: no copy of {url} could be kept: {e}', file=sys.stderr)


def known():
    """{file name: address} of the published files worth having before they are needed."""
    sys.path[:0] = [os.path.join(HERE, 'bake'), os.path.join(HERE, 'movement')]
    from cities.melbourne_trees import FILES
    from holidays import SOURCES
    return {**FILES, **SOURCES}


def line(rec):
    return f'{rec["fetched"][:10]}  {rec["bytes"] / 1e6:7.1f} MB' if rec else 'not kept'.ljust(22)


def main(args):
    if args[:1] == ['status']:
        missing = 0
        for name, url in known().items():
            rec = find(url); missing += not rec
            print(f'{line(rec)}  {name}  ({urlsplit(url).netloc})')
        from cities import city_trees
        rec = find(city_trees.address('melbourne'))
        print(f'{line(rec)}  the councils\' trees of the last whole Melbourne bake, for while any of their files is missing')
        print(f'{missing} not kept, in {root()}')
    elif args[:1] == ['fill'] and set(args[1:]) <= {'--refresh'}:
        failed = 0
        for name, url in known().items():
            if '--refresh' not in args and find(url): continue
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, 'file')
                try: _fetch(url, p); rec = keep(url, p); print(f'kept {name}, {rec["bytes"] / 1e6:.1f} MB', flush=True)
                except Exception as e: failed += 1; print(f'failed {name}: {e}', flush=True)  # noqa: BLE001
        return 1 if failed else 0
    elif args[:1] == ['adopt'] and args[1:]:
        names = known()
        for top in args[1:]:
            for d, _, files in os.walk(top):
                for f in files:
                    p = os.path.join(d, f)
                    if f not in names: continue
                    had = find(names[f])
                    if had and had['fetched'] >= _utc(os.path.getmtime(p)): continue
                    try: keep(names[f], p); print(f'kept {f} from {d}')
                    except ValueError as e: print(f'left {p}: {e}')
    else: print(__doc__); return 2
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
