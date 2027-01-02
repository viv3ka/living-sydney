"""Pictures for hand-built landmarks: painting, lettering and low carving that the app draws on a flat face with its colours and its relief, in
place of thousands of cut-out triangles.

A `Canvas` is drawn in metres, each patch with a colour and a height; PICTURES names every picture and the modules that draw them, and run as a
program this file packs them into one sheet and writes what the app reads:

  CITY=melbourne .geo/venv/bin/python tools/bake/pictures.py

  web/static/pictures/<city>.webp     the sheet: colours in its upper half, heights in its lower half
  web/src/engine/pictures.json        for each city a row for every face that wears a picture: its middle east and north and its foot in metres on
                                      the map, its width and height, the picture's place on the sheet, whether it repeats upward, its relief, its fold

A model wears one by `hang(paint, place)`: the mesh whose colour is (1, row, 255) under LAMPLIT, a colour no lamplit thing has, which the building
shader (web/src/engine/buildings.ts) takes as 'picture `row`'. Where a point of the mesh falls on the picture follows from where it stands, so the mesh
may be any shape: across the face from its middle, as seen from in front, and up from its foot. Front and back, and all four sides of a square post,
wear it alike, and lettering reads the right way on each. Keep row numbers as they are once a city has been baked with them: add new places at the end.
"""
import importlib, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt

SS, GUTTER = 4, 8                       # drawn this many times finer than kept; the sheet's space round each picture, filled from its edges
SHEET = (2048, 1536)
CITIES = {'melbourne': ['cities.melbourne_chinatown_gates', 'cities.melbourne_cohen_place', 'cities.melbourne_little_bourke', 'cities.melbourne_chinese_museum', 'cities.melbourne_princess', 'cities.melbourne_comedy', 'cities.melbourne_palais', 'cities.melbourne_epiphany', 'cities.melbourne_kmt_past'],
          'sydney': ['cities.sydney_luna_park_past']}         # modules with pictures() -> {name: Canvas} and PLACES -> [Place], in the rows' order
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', '..', 'web')


def encode(v): v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)
def decode(v): return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def soft(h):
    """A strong colour as a photograph shows it, drawn in toward its own grey: the app's light takes the weakest of a strong colour's three parts to nothing, and a red wall comes out as a lamp."""
    c = hexed(h); g = .3 * c[0] + .59 * c[1] + .11 * c[2]; return tuple(min(255, round(v * .78 + g * .14 + 18)) for v in c)
def hexed(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(h, str) else tuple(h)


class Canvas:
    """A picture w by h metres at `ppm` pixels to the metre: u from its middle to the right, w up from its foot. Colours are as photographs show them."""
    def __init__(s, w, h, ppm, ground='#808080', height=0.0, repeat=False):
        s.w, s.h, s.k, s.repeat = w, h, ppm * SS, repeat; s.size = (round(w * ppm), round(h * ppm)); n = (s.size[0] * SS, s.size[1] * SS)
        s.c, s.z = Image.new('RGB', n, hexed(ground)), Image.new('F', n, height); s.kx, s.ky = n[0] / w, n[1] / h
    def xy(s, pts): return [((u + s.w / 2) * s.kx, (s.h - v) * s.ky) for u, v in pts]
    def patch(s, colour, poly, height=None):
        """A shapely outline, its holes left as they are. On a picture that repeats, what passes its head comes in at its foot."""
        for q in getattr(poly, 'geoms', [poly]):
            if q.is_empty or q.geom_type != 'Polygon': continue
            m = Image.new('L', s.c.size, 0); d = ImageDraw.Draw(m)
            for dy in ((-s.h, 0, s.h) if s.repeat else (0,)):
                d.polygon(s.xy([(u, v + dy) for u, v in q.exterior.coords]), fill=255); [d.polygon(s.xy([(u, v + dy) for u, v in r.coords]), fill=0) for r in q.interiors]
            s.c.paste(hexed(colour), mask=m); s.z.paste(height, mask=m) if height is not None else None
    def line(s, colour, pts, width, height=None):
        from shapely.geometry import LineString
        s.patch(colour, LineString(pts).buffer(width / 2, quad_segs=3), height)
    def labels(s, lab, u0, v1, ppm, colours, heights, clip=None, mirror=False):
        """A tracing laid down with its upper left corner at (u0, v1): an array of numbers, each a colour and a height; 0 leaves what is there."""
        a = lab[:, ::-1] if mirror else lab; x0, y0 = s.xy([(u0, v1)])[0]; W, H = round(a.shape[1] / ppm * s.kx), round(a.shape[0] / ppm * s.ky)
        im = Image.fromarray(a).resize((W, H), Image.NEAREST); b = np.asarray(im); m = np.isin(b, list(colours))
        if clip is not None: k = Image.new('L', s.c.size, 0); d = ImageDraw.Draw(k); [d.polygon(s.xy(q.exterior.coords), fill=255) for q in getattr(clip, 'geoms', [clip])]; m &= np.asarray(k.crop((round(x0), round(y0), round(x0) + W, round(y0) + H))) > 0
        lut = np.zeros((256, 3), 'u1'); hz = np.zeros(256, 'f4')
        for i, c in colours.items(): lut[i] = hexed(c); hz[i] = heights.get(i, 0)
        mask = Image.fromarray(m.astype('u1') * 255); s.c.paste(Image.fromarray(lut[b]), (round(x0), round(y0)), mask); s.z.paste(Image.fromarray(hz[b]), (round(x0), round(y0)), mask)
    def soften(s):
        """Every colour through `soft`."""
        a = np.asarray(s.c, 'f4'); g = a @ np.array([.3, .59, .11], 'f4'); s.c = Image.fromarray(np.minimum(a * .78 + g[..., None] * .14 + 18, 255).astype('u1')); return s
    def kept(s, gain, round_=.004):
        """(colours as the app's paint, heights from 0 to 1) at the size kept, edges rounded off over `round_` metres."""
        n = s.size; c = decode(np.asarray(s.c, 'f4') / 255) * gain; c = np.minimum(c, 1).reshape(n[1], SS, n[0], SS, 3).mean((1, 3)); m = 'wrap' if s.repeat else 'nearest'
        z = gaussian_filter(np.asarray(s.z), (round_ * s.ky, round_ * s.kx), mode=(m, 'nearest')).reshape(n[1], SS, n[0], SS).mean((1, 3)); return c, np.clip(z, 0, 1)


class Place:
    """A face that wears a picture: its middle (east, north) and foot in metres on the map, and how many metres its relief stands from 0 to 1. With `fold`
    the picture is worn twice, its left edge that many metres to the right of the middle and, turned over, as many to the left."""
    def __init__(s, picture, at, foot, relief=.012, fold=0): s.picture, s.at, s.foot, s.relief, s.fold = picture, at, foot, relief, fold


def hang(paint, row):
    from cities.painted import LAMPLIT, Mesh
    return paint.m.setdefault(((1, row, 255), LAMPLIT), Mesh())


def pack(pics):
    """{name: (x, y, w, h)} on the sheet: tallest first, each on the first shelf with room."""
    at, shelves, foot, g = {}, [], 0, 2 * GUTTER
    for k, p in sorted(pics.items(), key=lambda e: -e[1].size[1]):
        w, h = p.size; on = next((q for q in shelves if q[1] + w + g <= SHEET[0]), None)
        if on is None: on = [foot, 0]; shelves.append(on); foot += h + g
        assert on[0] + h + g <= SHEET[1] and w + g <= SHEET[0], f'no room on the sheet for {k}'
        at[k] = (on[1] + GUTTER, on[0] + GUTTER, w, h); on[1] += w + g
    return at


def build(city, gain=1.2):
    mods = [importlib.import_module(m) for m in CITIES[city]]; pics = {k: v for m in mods for k, v in m.pictures().items()}; at = pack(pics); W, H = SHEET
    c, z, own = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'), np.zeros((H, W), bool)
    for k, p in pics.items():
        x, y, w, h = at[k]; a, b = p.kept(gain); g = GUTTER; pad = ((g, g), (0, 0)); a = np.pad(np.pad(a, (*pad, (0, 0)), 'wrap' if p.repeat else 'edge'), ((0, 0), (g, g), (0, 0)), 'edge'); b = np.pad(np.pad(b, pad, 'wrap' if p.repeat else 'edge'), ((0, 0), (g, g)), 'edge')
        s = np.s_[y - g:y + h + g, x - g:x + w + g]; c[s], z[s], own[s] = a, b, True
    i = distance_transform_edt(~own, return_distances=False, return_indices=True); c, z = c[tuple(i)], z[tuple(i)]          # the bare sheet takes the nearest picture's colours, so the coarse copies of it do not go dark
    sheet = (encode(np.concatenate([c, np.repeat(z[..., None], 3, 2)])) * 255 + .5).astype('u1'); rows = []
    for q in [q for m in mods for q in m.PLACES]:
        p = pics[q.picture]; x, y, w, h = at[q.picture]; rows.append([round(q.at[0], 3), round(q.at[1], 3), round(q.foot, 3), round(p.w, 4), round(p.h, 4), x, y, w, h, int(p.repeat), q.relief, q.fold])
    return sheet, rows


if __name__ == '__main__':
    sys.path.insert(0, HERE); import pictures; city = os.environ['CITY']; sheet, rows = pictures.build(city); out = os.path.join(WEB, 'static/pictures'); os.makedirs(out, exist_ok=True)
    Image.fromarray(sheet).save(os.path.join(out, city + '.webp'), quality=90, method=6); f = os.path.join(WEB, 'src/engine/pictures.json'); d = json.load(open(f)) if os.path.exists(f) else {}
    d[city] = rows; open(f, 'w').write('{\n' + ',\n'.join(f' "{k}": [\n' + ',\n'.join('  ' + json.dumps(r) for r in v) + '\n ]' for k, v in sorted(d.items())) + '\n}\n')
    print(len(rows), 'places;', os.path.getsize(os.path.join(out, city + '.webp')) // 1000, 'kB')
