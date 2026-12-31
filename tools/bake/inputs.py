"""The city's bake inputs (tools/bake/cities/<id>.py), for tools/bake.sh.
  inputs.py env         shell assignments: OSM_URL OSM_FILE OSM_CLIP CLIP_BOX BOUNDS I3S HAG TRANSIT
  inputs.py misc DIR    download the city's optional plain inputs, and its neighbourhoods, into DIR
  inputs.py dtm DIR     fetch the city's ground model into DIR as *dtm*.tif, if it has a source; tiles already there are kept
"""
import os, sys, shlex, requests
from geo import S, W, N, E
from rules import C
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import archive
def covers(b): return b is None or (b[0] <= S - .02 and b[1] <= W - .02 and b[2] >= N + .02 and b[3] >= E + .02)
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path): return
    def fetch(part):
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(part, 'wb') as f:
                for b in r.iter_content(1 << 20): f.write(b)
    archive.download(url, path, fetch)
if sys.argv[1] == 'env':
    url = next(u for u, b in C.OSM if covers(b))
    v = dict(OSM_URL=url, OSM_FILE=url.rsplit('/', 1)[1], OSM_CLIP=int(C.OSM_CLIP), CLIP_BOX=f'{W - .03},{S - .03},{E + .03},{N + .03}', BOUNDS=f'{S},{W},{N},{E}',
             I3S=int(C.I3S), HAG=C.HAG or '', TRANSIT=int(C.TRANSIT_SHAPES))
    print('\n'.join(f'{k}={shlex.quote(str(x))}' for k, x in v.items()))
elif sys.argv[1] == 'misc':
    d = sys.argv[2]
    for f, u in C.MISC.items():
        try: get(u, f'{d}/{f}')
        except Exception as e:  # noqa: BLE001  the city may have something to stand in for the file (cities/melbourne_trees.py)
            if not getattr(C, 'stands_in', lambda f: False)(f): raise
            print(f'inputs: no {f} ({e}); baking without it', file=sys.stderr, flush=True)
    h = f'{d}/hoods.geojson'
    if not os.path.exists(h) and hasattr(C, 'fetch_hoods'): C.fetch_hoods(h, (S, W, N, E))
    b = f'{d}/banks.geojson'
    if not os.path.exists(b) and hasattr(C, 'fetch_banks'): C.fetch_banks(b, (S, W, N, E))
elif sys.argv[1] == 'dtm':
    d = sys.argv[2]
    if hasattr(C, 'fetch_dtm'): C.fetch_dtm(d, (S, W, N, E))
    if os.environ.get('CUTTINGS') == '1' and hasattr(C, 'fetch_fine'): C.fetch_fine(d, (S, W, N, E))   # on trial (cuttings.py)
