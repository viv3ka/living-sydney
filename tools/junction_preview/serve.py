"""The junction editor's preview server: the roads generator (build.py) rebuilt from a contributor's numbers.

  python serve.py LAYERS.pkl [PORT]     -> http://localhost:PORT/preview.html

Serves docs/geowiki-tool, and answers POST /build with {"case": 2, "over": {"<feature>.<name>": value}} by running
build.build on the roads around that case with those overrides, and returning what it built: the meshes, every number
it used and where it came from, and the features a contributor can drag. Only the case's neighbourhood of the layers is
kept in memory, so a rebuild reads nothing from disk.
"""
import sys, os, json, time, pickle, math
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from shapely.geometry import box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'geowiki-tool')
KEEP = 400.0          # m about each case kept from the layers
SHOWN = ('road', 'paint', 'kerb', 'footpath', 'structure')    # the ground mesh is display only: the photograph is under it

def crop(L, case):
    _, cx, cy, *_ = case; clip = box(cx - KEEP, cy - KEEP, cx + KEEP, cy + KEEP)
    return {'road': [r for r in L['road'] if r[0].intersects(clip)], 'sign': [s for s in L['sign'] if abs(s[0] - cx) < KEEP and abs(s[1] - cy) < KEEP]}

def rebuild(sub, case, over):
    t = time.perf_counter(); r = build.build(sub, *case[:5], over=over); ms = (time.perf_counter() - t) * 1000
    r['meshes'] = [m for m in r['meshes'] if m['name'] in SHOWN]; del r['osm']
    r['ms'] = round(ms, 1); return r

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
    def do_POST(self):
        if self.path != '/build': return self.send_error(404)
        q = json.loads(self.rfile.read(int(self.headers['Content-Length'])) or b'{}'); i = int(q.get('case', 2))
        try: body = json.dumps(rebuild(SUBS[i], build.CASES[i], q.get('over') or {}), default=float).encode()
        except Exception as e: return self.send_error(400, str(e))
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

if __name__ == '__main__':
    t = time.time(); L = pickle.load(open(sys.argv[1], 'rb'))
    SUBS = {i: crop(L, c) for i, c in enumerate(build.CASES)}; del L
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8932
    print(f'layers read and cropped in {time.time() - t:.1f} s; http://localhost:{port}/preview.html', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
