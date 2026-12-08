"""Fit a junction's numbers (traced.py's fit, tools/bake/traces/<city>/*.json) to an open photograph of it.

  .geo/venv/bin/python tools/bake/fit_junction.py FIT.json LAYERS.pkl [--photo PHOTO.jpg] [--check OUT.jpg] [--free a,b,..] [--keep]

A photograph is too noisy to read a kerb off: shadows, tree crowns and dust on the seal all make edges that are not kerbs.
So no edge is looked for. The junction is drawn from its numbers as traced.fitted draws it, and every pixel the drawing
covers is asked whether it looks like sealed road. The numbers are moved until the drawing covers as much that does, and as
little that does not, as it can. A kerb is then a straight line or an arc held by hundreds of pixels along its whole length,
and a shadow across it moves it nowhere. Pixels in shadow or under a crown, and ground OpenStreetMap maps as another road or
a car park, say next to nothing; a footpath it maps beside the road counts against. Each number is held lightly to where it started, so a kerb that shows along part of its
length is placed by that part, and one that shows nowhere stays where OpenStreetMap's lanes put it.
Ground more than a few metres from where the starting numbers put the junction counts against, so the starting numbers
must be roughly right: OpenStreetMap's node, a bearing read off the photograph, widths within a lane or so.

The photograph is NSW Spatial Services' (CC BY 4.0), fetched as tiles around the fit's node when --photo names no file yet.
FIT.json's free numbers are written back (--keep leaves the file alone); the rest of it, the islands and the radius measured
by hand among them, is left as it is. --free names the numbers to move, by path: through.left, sides.0.bearing, ...
--check draws the fitted junction over the photograph, and beside it (OUT.evidence.png) what each pixel said: green for
road, red against, black for nothing.
"""
import sys, os, io, json, math, pickle, argparse
import numpy as np, shapely
from shapely.geometry import Point
from scipy import ndimage, optimize
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo, junctions, traced

R = 6378137.0
TILES = 'https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/{z}/{y}/{x}'
FREE = 'through.left,through.left_ahead,through.right,sides.0.at,sides.0.bearing,sides.0.width,sides.0.radius.right'
STEPS = {'left': 0.8, 'right': 0.8, 'left_ahead': 0.8, 'right_ahead': 0.8, 'left_taper': 0.01, 'right_taper': 0.01, 'at': 4.0, 'bearing': 3.0, 'width': 0.8, 'radius.left': 2.0, 'radius.right': 15.0}
HOLD = 30.0         # what it costs a number to stand one step from where it started, so that one nothing shows stays there
SHADE = 0.30        # darker than this is shadow, which shows nothing
NOTHING = -0.02     # what a pixel that shows nothing costs to cover: a kerb nothing shows is not pushed out
THIN = 4            # seal narrower than about twice this many pixels is not seal
BRIGHT = 0.52       # grey and brighter than this is paint, concrete or a guardrail, on the road or off it: nothing either way
PATH = 0.8          # a mapped footpath counts against for this far either side of its line
DOWN = 3            # the photograph is compared at a third of its size
REACH = 8.0         # how far a kerb may be found from where the starting numbers put it


def fetch(lat, lon, half, z, path):
    """A mosaic of NSW's photograph `half` metres each way from a point, and where it lies (web mercator)."""
    import requests
    O = math.pi * R; x, y = R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)); h = half / math.cos(math.radians(lat))
    res = 2 * O / (256 * 2 ** z); tx0, tx1 = int((x - h + O) / (res * 256)), int((x + h + O) / (res * 256)); ty0, ty1 = int((O - (y + h)) / (res * 256)), int((O - (y - h)) / (res * 256))
    im = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256)); s = requests.Session()
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            r = s.get(TILES.format(z=z, y=ty, x=tx), timeout=60); r.raise_for_status(); im.paste(Image.open(io.BytesIO(r.content)).convert('RGB'), ((tx - tx0) * 256, (ty - ty0) * 256))
    im.save(path, quality=92); json.dump(dict(x0=tx0 * res * 256 - O, y1=O - ty0 * res * 256, res=res), open(path + '.json', 'w'))


def get(doc, path):
    for k in path.split('.'): doc = doc[int(k)] if isinstance(doc, list) else doc[k]
    return doc
def put(doc, path, v):
    ks = path.split('.')
    for k in ks[:-1]: doc = doc[int(k)] if isinstance(doc, list) else doc[k]
    doc[ks[-1]] = v


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('fit'); ap.add_argument('layers'); ap.add_argument('--photo'); ap.add_argument('--check'); ap.add_argument('--free', default=FREE); ap.add_argument('--keep', action='store_true')
    a = ap.parse_args(); doc = json.load(open(a.fit, encoding='utf-8')); lon, lat = doc['node']
    photo = a.photo or os.path.splitext(a.fit)[0] + '.photo.jpg'
    if not os.path.exists(photo): fetch(lat, lon, 75, 21, photo)
    M = json.load(open(photo + '.json')); rgb = np.asarray(Image.open(photo).convert('RGB')).astype(np.float32) / 255
    def px(p):      # the bake's metres -> the photograph's pixels
        lo, la = geo.inv(np.asarray(p)[..., 0], np.asarray(p)[..., 1]); mx, my = R * np.radians(lo), R * np.log(np.tan(np.pi / 4 + np.radians(la) / 2))
        return np.column_stack([(mx - M['x0']) / M['res'], (M['y1'] - my) / M['res']])
    # the roads about the node, as junctions.py needs them: only their lines and classes matter here
    L = pickle.load(open(a.layers, 'rb')); here = Point(*(float(v) for v in geo.fwd(lon, lat))); roads, kinds, paths = [], [], []
    for g, c, link, br, tn, ly, name, *rest in L['road']:
        if tn or g.distance(here) > 220 or (rest[5] == 'footway' and g.length < 4): continue
        if c == 8 and (rest[8] or {}).get('footway') != 'crossing': paths.append(g)      # a footpath beside the road, not one across it
        roads.append(junctions.Road(g, 8.0, c, 0, 2, name, ok=not br and c <= 6 and rest[2] not in ('driveway', 'parking_aisle', 'drive-through'))); kinds.append((c, rest[2]))
    J = junctions.build(roads); f0 = traced.read_fit(doc, geo.fwd)
    j = min((q for q in J.list if q.kind == 'priority'), key=lambda q: math.hypot(*(q.p - f0.node)))
    print('junction', [round(float(v), 1) for v in j.p], 'arms', [(roads[q.k].name, round((90 - math.degrees(q.th)) % 360)) for q in j.arms], 'through', j.through)
    def raster(g, size, scale):
        im = Image.new('L', size, 0); d = ImageDraw.Draw(im)
        for q in shapely.get_parts(g):
            if q.geom_type != 'Polygon': continue
            d.polygon([tuple(v) for v in px(shapely.get_coordinates(q.exterior)) / scale], fill=1)
            for r in q.interiors: d.polygon([tuple(v) for v in px(shapely.get_coordinates(r)) / scale], fill=0)
        return np.asarray(im) > 0
    # what each pixel says: +1 sealed road, -1 not, next to nothing where it is in shadow, under a crown or another road's
    s = ndimage.uniform_filter(rgb, (5, 5, 1)); V = s.max(2); warm = s[..., 0] - s[..., 2]; green = s[..., 1] - (s[..., 0] + s[..., 2]) / 2
    e = np.clip((0.065 - warm) / 0.03, -1, 1); e[(V > BRIGHT) & (warm < 0.05)] = NOTHING; e[(V < SHADE) | (green > 0.02)] = NOTHING
    # seal is broad: a sliver that looks like it (the blur along a guardrail, a painted line or a shadow's edge) says nothing
    thin = (e > 0.3) & ~ndimage.binary_opening(e > 0.3, iterations=THIN); e[thin] = NOTHING
    mine = {seg[0] for q in j.arms for seg in q.segs}; mask = Image.new('L', (rgb.shape[1], rgb.shape[0]), 0); md = ImageDraw.Draw(mask)
    other = [roads[k].g.buffer(5.0 if kinds[k][0] <= 5 else 3.0) for k in range(len(roads)) if k not in mine and kinds[k][0] <= 6]
    other += [q for g, cls, *_ in L['area'] if cls == 'parking' and g.distance(here) < 220 for q in shapely.get_parts(g) if q.geom_type == 'Polygon']
    for g in other:
        for q in shapely.get_parts(g): md.polygon([tuple(v) for v in px(shapely.get_coordinates(q.exterior))], fill=255)
    e[np.asarray(mask) > 0] = NOTHING
    # a footpath OpenStreetMap maps is not carriageway, whatever its colour: in shade its concrete is as grey as the seal
    mask = Image.new('L', (rgb.shape[1], rgb.shape[0]), 0); md = ImageDraw.Draw(mask)
    for g in paths: md.line([tuple(v) for v in px(shapely.get_coordinates(g))], fill=255, width=max(1, int(round(2 * PATH * math.cos(math.radians(lat)) / M['res']))))
    e[np.asarray(mask) > 0] = -1.0
    # the search stays near where it starts: ground further than REACH from the starting drawing is not this junction's
    e[~raster(traced.fitted(f0, j, whole=True).surface.buffer(REACH), (rgb.shape[1], rgb.shape[0]), 1)] = -1.0
    h, w = (e.shape[0] // DOWN) * DOWN, (e.shape[1] // DOWN) * DOWN; E = e[:h, :w].reshape(h // DOWN, DOWN, w // DOWN, DOWN).mean((1, 3))

    free = [k for k in a.free.split(',') if k]; x0 = np.array([float(get(doc, k)) for k in free]); step = np.array([next(v for s_, v in STEPS.items() if k.endswith(s_)) for k in free])
    def drawn(x, whole=True):
        d = json.loads(json.dumps(doc))
        for k, v in zip(free, x): put(d, k, float(v))
        return traced.fitted(traced.read_fit(d, geo.fwd), j, whole=whole), d
    def cost(x):
        try: t, _ = drawn(x)
        except Exception: return 1e9
        return -float(E[raster(t.surface, (E.shape[1], E.shape[0]), DOWN)].sum()) + HOLD * float((((x - x0) / step) ** 2).sum())
    print('before', dict(zip(free, np.round(x0, 3))), 'agreement', round(-cost(x0)))
    x = x0
    for _ in range(3):      # the search is restarted from where it stopped, with a fresh spread, until it stays put
        r = optimize.minimize(cost, x, method='Nelder-Mead', options=dict(initial_simplex=np.vstack([x] + [x + step * np.eye(len(x))[i] for i in range(len(x))]), xatol=0.02, fatol=0.5, maxiter=1500))
        moved = np.abs(r.x - x) / step; x = r.x
        if moved.max() < 0.05: break
    t, out = drawn(x, whole=False)
    for k, v in zip(free, x): put(out, k, round(float(v), 4 if 'taper' in k else 2))
    print('after ', {k: get(out, k) for k in free}, 'agreement', round(-cost(x)), 'surface', round(t.surface.area), 'm2')
    if not a.keep: json.dump(out, open(a.fit, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(a.fit, 'a').write('\n')
    if a.check:
        ev = np.zeros(E.shape + (3,), 'u1'); ev[..., 1] = (np.clip(E, 0, 1) * 255).astype('u1'); ev[..., 0] = (np.clip(-E, 0, 1) * 255).astype('u1')
        Image.fromarray(ev).resize((E.shape[1] * DOWN, E.shape[0] * DOWN), Image.NEAREST).save(os.path.splitext(a.check)[0] + '.evidence.png')
        im = Image.open(photo).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); t = traced.fitted(traced.read_fit(out, geo.fwd), j)
        for q in shapely.get_parts(t.surface):
            d.polygon([tuple(v) for v in px(shapely.get_coordinates(q.exterior))], fill=(0, 230, 255, 36)); d.line([tuple(v) for v in px(shapely.get_coordinates(q.exterior))], fill=(0, 230, 255, 255), width=3)
        for g in t.islands: d.line([tuple(v) for v in px(shapely.get_coordinates(g.exterior))], fill=(255, 60, 200, 255), width=3)
        for p, pat in t.paint: d.line([tuple(v) for v in px(p)], fill=(255, 255, 0, 255), width=2)
        c = px(np.array([j.p]))[0]; b = [int(v) for v in (c[0] - 700, c[1] - 800, c[0] + 700, c[1] + 800)]; im.crop(b).save(a.check, quality=90)
