"""Trip ends: G's arrays on the 100 m grid and S's stops (docs/active-travel/handoff-ends.md and handoff-stations.md), read
as masses for the model's components.

Neither is committed: both are in .geo/<city>/movement/ (G's .npy files and grid.json; S's stops.npz), each described by its
manifest in shared/movement/<city>/ (ends.manifest.json, ends.stops.manifest.json). The model reads both manifests' dates and
the arrays' own bytes into the digest of every cached load, so a rerun of tools/movement/ends.py (a TableBuilder table saved,
say) or of tools/movement/stops.py is taken in by the next run of the model.
"""
import json, os, sys
import numpy as np

from . import network as N

sys.path.insert(0, os.path.join(N.ROOT, 'tools', 'movement'))
from endslib.grid import Grid  # noqa: E402  (G's grid: the bake's frame cut into 100 m cells)

DAYS = ('weekday', 'saturday', 'sunday')
# Bands of the day the scales are fitted by: five on a weekday, and a Saturday and a Sunday whole.
BANDS = {'night': (0, 7), 'am': (7, 10), 'mid': (10, 16), 'pm': (16, 19), 'eve': (19, 24)}
BAND_KEYS = tuple(BANDS) + ('saturday', 'sunday')


def movement_dir(city, root=N.ROOT): return os.path.join(root, '.geo', city, 'movement')


class Ends:
    def __init__(self, city, root=N.ROOT):
        self.city, self.root, self.dir = city, root, movement_dir(city, root)
        with open(os.path.join(self.dir, 'grid.json'), encoding='utf-8') as f: self.g = json.load(f)
        self.cell, self.x0, self.n0, self.w, self.h = self.g['cell'], self.g['x0'], self.g['n0'], self.g['w'], self.g['h']
        self.grid = Grid(city)
        assert (self.grid.x0, self.grid.n0, self.grid.w, self.grid.h) == (self.x0, self.n0, self.w, self.h), 'grid.json and the bake frame disagree'
        self._a = {}
        man = os.path.join(root, 'shared', 'movement', city, 'ends.manifest.json')
        self.manifest = json.load(open(man, encoding='utf-8')) if os.path.exists(man) else {}
        sm = os.path.join(root, 'shared', 'movement', city, 'ends.stops.manifest.json')
        self.stops_manifest = json.load(open(sm, encoding='utf-8')) if os.path.exists(sm) else {}

    def a(self, name):
        """A 100 m array (h, w), float64, NaN as 0."""
        if name not in self._a:
            p = os.path.join(self.dir, name + '.npy')
            self._a[name] = np.nan_to_num(np.load(p).astype(np.float64)) if os.path.exists(p) else np.zeros((self.h, self.w))
        return self._a[name]

    def has(self, name): return os.path.exists(os.path.join(self.dir, name + '.npy'))

    def centres(self):
        """East and north of every cell's centre, (h, w) each."""
        c = np.arange(self.w) * self.cell + self.x0 + self.cell / 2; r = np.arange(self.h) * self.cell + self.n0 + self.cell / 2
        return np.meshgrid(c, r)

    def journeys(self, mode):
        """G's journeys to work by pair of units: (o, d flat indices on its unit grid, flow, unit metres, standing)."""
        unit = 500 if mode == 'walk' else 1000
        z = np.load(os.path.join(self.dir, f'od_{"walk" if mode == "walk" else "ride"}_{unit}m.npz'))
        info = self.manifest.get('arrays', {}).get(f'od_{"walk" if mode == "walk" else "ride"}_{unit}m', {})
        return z['o'], z['d'], z['flow'], unit, info.get('standing'), info

    def stamp(self):
        """What the cached loads depend on in the trip ends: each manifest's build time and every array file's size and time."""
        files = sorted(f for f in os.listdir(self.dir) if f.endswith(('.npy', '.npz', '.csv')))
        return [self.manifest.get('built'), self.stops_manifest.get('asof')] + [(f, os.path.getsize(os.path.join(self.dir, f)), int(os.path.getmtime(os.path.join(self.dir, f)))) for f in files]


class Stops:
    """S's stops: every station, stop and wharf with alightings and boardings by kind of day and hour. `cls` is rail (trains
    and wharves), tram (Melbourne's trams, Sydney's light rail) or bus. Melbourne's stations count a change of trains twice:
    their figures are multiplied by streetShare here (handoff-stations.md, "What M and L must know")."""

    def __init__(self, ends):
        z = np.load(os.path.join(ends.dir, 'stops.npz'))
        srcs = ends.stops_manifest.get('sources', [])
        self.id, self.kind, self.name = z['id'], z['kind'], z['name']
        x, n = ends.grid.fwd(z['lon'], z['lat']); self.xy = np.column_stack([x, n])
        sid = np.array([srcs[i]['id'] if 0 <= i < len(srcs) else '' for i in z['src']])
        self.src = sid; self.basis = z['basis']
        cls = np.full(len(sid), 'bus', object)
        cls[(self.kind == 'station') | (self.kind == 'wharf')] = 'rail'
        cls[np.char.endswith(sid.astype(str), ':tram') | np.char.endswith(sid.astype(str), ':lr')] = 'tram'
        self.cls = cls.astype(str)
        share = np.nan_to_num(z['streetShare'], nan=1.0).clip(0, 1)
        self.share = np.where(self.kind == 'station', share, 1.0)
        self.alight = np.nan_to_num(z['alight'].astype(np.float64)) * self.share[:, None, None]
        self.board = np.nan_to_num(z['board'].astype(np.float64)) * self.share[:, None, None]

    def band(self, what, band):
        """People alighting (or boarding) in a band: a weekday band's hours summed, or a Saturday's or Sunday's day."""
        a = self.alight if what == 'alight' else self.board
        if band in DAYS[1:]: return a[:, DAYS.index(band)].sum(1)
        h0, h1 = BANDS[band]; return a[:, 0, h0:h1].sum(1)

    def day(self, what, day='weekday'):
        a = self.alight if what == 'alight' else self.board
        return a[:, DAYS.index(day)].sum(1)
