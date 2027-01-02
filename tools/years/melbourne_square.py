"""Federation Square through the years: the cutting beside Flinders Street that held Princes Bridge station until the deck of 1999, the station's street
building until 1964, its platforms, and the towers that stood over them from 1967 to 1997 (melbourne_princes_bridge_station.py, melbourne_princes_bridge_platforms.py and
melbourne_princes_gate.py in tools/bake/cities, whose headers have their sources).

`pieces(level)` gives (vertices, faces, (tint, r, g, b), from, to, rises), as melbourne_station.py does. The square itself is the map's own
model (tools/bake/cities/melbourne_federation_square.py). Its ground is baked at the height of the square's floor, and would cover the
railway in earlier years, so the map leaves out the ground inside PIT while the cutting stands (web/src/engine/era.ts, inPit). Nothing is
drawn under that hole but the sea, so what is here must close it: a floor, and a wall along every edge. docs/PRINCES_BRIDGE_STATION.md
has the sources and what is not known.

MEASURED  the two tracks beside the island, where OpenStreetMap has them as razed (ways 1492464502 and 1492464503), from b -5.
MEASURED  platform 14's southern edge (way 1079190323); its track lies 1.5 m south of it, carried on straight to the east.
LIKELY    those two tracks ran on west under the plaza. Before 1964 tracks 15 and 16 lay beside the older, wider island, and 17 by the street's wall, all three from buffers at the
          street building's end, which moved when it was lengthened.
LIKELY    the floor's height: today's platforms are at 6.0 m in melbourne_station.py. Until 1964 the station's own tracks lay higher, drawn as half a metre.
GUESS     the tracks before 1910: one through line to 1879, and three beside the long platform after it, as a photograph of about 1885 has them but not where.
SEEN      the brick wall on Flinders Street with its railing, and the buffers' white beams (photographs of the 1930s and 1988).
NOT SO    the plain wall on the south: the yard was open to the river there. It stands only because the rest of the yard is not drawn.
NOT SO    the dark end at the east: the tracks ran on into the yard, where the map has Russell Street's extension today.
"""
import functools, gzip, json, os
import numpy as np
import cities.melbourne_princes_bridge_platforms as platforms
import cities.melbourne_princes_bridge_station as station
import cities.melbourne_princes_gate as gate
import cuttings, lod, slim
from geo import CITY_ID
from cities.classical import Frame
from cities.melbourne_federation_square import AXIS, LAT, LON, federation_square
from cities.painted import DARK, GARDENBRICK, Paint
from cities.sydney_landmarks import wind_outward

BASE = 9.5                                  # the street's height, m AHD
OPENED, DECKED, SQUARE = 1859, 1999, 2002
FLOOR = 4.95
W, E, END = -113.6, 97.0, -60.7             # Swanston Street, Russell Street's extension, and the street building's first east end, just behind its face
S, MID, N = 49.6, 62.7, 80.0                # across: the south edge, beyond platform 1 East, the street building's south wall, just behind its face, and Flinders Street
OUTLINE = [(W, S), (E, S), (E, N), (END, N), (END, MID), (W, MID)]
EDGES = [('south', (W, S), (E, S)), ('end', (E, S), (E, N)), ('street', (E, N), (END, N)), ('back', (END, N), (END, MID)), ('back', (END, MID), (W, MID)), ('end', (W, MID), (W, S))]
THROUGH = [((W, 58.0 - 1.3), (30.6, 56.7), (E, 56.1))]
LAST = [((-24.0, 63.9), (-5.5, 64.3), (E, 64.3)), ((-24.0, 74.1), (-5.4, 74.3), (E, 74.3))]      # either side of the island of 1964
ISLAND = lambda b: [((b, a), (E, a)) for a in (60.4, 74.1, 77.6)]                                # 15, 16 and the siding 17, from buffers at b
LONG = [((-57.0, a), (E, a)) for a in (59.8, 63.4, 67.0)]                                        # beside the long platform of 1879
REOPENED, WIDER, LONGER, GONE, CLOSED = 1879, 1910, 1930, 1964, 1997      # the long platform; the island; the street building lengthened; all of it down; the last platforms
THICK, LAP = .7, .3                         # the walls' thickness, and how much of it stands inside the hole's edge
F = Frame(LON, LAT, AXIS)
PIT = {'at': [round(float(q), 3) for q in F.O[:2]] + [round(float(q), 6) for q in F.B[:2]], 'boxes': [[W, E, S, MID], [END, E, MID - .01, N]], 'from': OPENED, 'to': DECKED}


@functools.lru_cache(None)
def _ground():
    C = f'{os.path.dirname(os.path.abspath(__file__))}/../../web/public/{CITY_ID}/city'; m = json.load(open(C + '/meta.json'))
    return slim.Land(m, gzip.open(C + '/height.bin.gz').read()).H / 16, cuttings.load(C + '/cuts.bin.gz', m['gw'], m['gh']), m['cell'], m['gx0'], m['gn0']


def ground(b, a):
    """The ground as the map draws it at (b, a), m AHD."""
    p = F.O + F.B * b + F.A * a; return float(cuttings.height(*_ground(), np.array([p[0]]), np.array([p[1]]))[0])


def slab(m, p, q, inward, d0, d1, lo, hi):
    """A solid along p to q, from d0 to d1 toward `inward`, its bottom and top each given at p and at q."""
    P = [np.add(p, np.multiply(inward, d0)), np.add(q, np.multiply(inward, d0)), np.add(q, np.multiply(inward, d1)), np.add(p, np.multiply(inward, d1))]
    v = np.array([F.O + F.B * b + F.A * a + np.array([0, 0, z]) for zs in (lo, hi) for (b, a), z in zip(P, (zs[0], zs[1], zs[1], zs[0]))])
    f = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [t for i in range(4) for j in [(i + 1) % 4] for t in ([i, j, 4 + j], [i, 4 + j, 4 + i])]); m.add(v, wind_outward(v, f))


def cutting():
    """The floor and the walls, which close the hole."""
    p = Paint(1.15); ballast, plain, brick, cope, dark = p('#8f8578', DARK), p('#aaa294', DARK), p('#b08472', GARDENBRICK), p('#b5ab9b', DARK), p('#1b1a1a', DARK)
    for b0, b1, a0, a1 in ((W, E, S, MID), (END, E, MID, N)): F.block(ballast, (b0 - .3, b1 + .3, a0 - .3, a1 + .3 if a1 == N else a1), FLOOR - .6, FLOOR)
    for kind, c0, c1 in EDGES:
        c0, c1 = np.array(c0), np.array(c1); L = np.linalg.norm(c1 - c0); u = (c1 - c0) / L; inward = np.array([-u[1], u[0]]); n = max(1, round(L / 4)); at = [c0 + u * t for t in np.linspace(0, L, n + 1)]; top = tops(at, inward)
        for i in range(n):
            t = top[i], top[i + 1]; ends = (THICK - LAP if i == 0 else 0, THICK - LAP if i == n - 1 else 0); a, b = at[i] - u * ends[0], at[i + 1] + u * ends[1]
            slab(brick if kind in ('street', 'back') else plain, a, b, inward, LAP - THICK, LAP, (FLOOR - .5,) * 2, t); slab(cope, a, b, inward, LAP - THICK - .08, LAP + .08, t, tuple(z + .16 for z in t))
        if kind == 'end': slab(dark, c0 + u * .8, c1 - u * .8, inward, LAP, LAP + .06, (FLOOR - .1,) * 2, (min(top) - 1.0,) * 2)      # the way in under the street
    return p


def tops(at, inward):
    """A wall's top follows the ground behind it, and its coping covers the edge of the hole."""
    return [max(ground(*(q - inward * d)) for d in (0, .25, .5)) + .06 for q in at]


def railing(b0, b1):
    """The iron rail along Flinders Street, on the wall's coping."""
    p = Paint(1.15); iron = p('#3d3f40', DARK); n = max(1, round((b1 - b0) / 4)); at = [np.array([b, N]) for b in np.linspace(b1, b0, n + 1)]; u, inward = np.array([-1., 0]), np.array([0, -1.]); top = tops(at, inward)
    for a, b, t in zip(at, at[1:], zip(top, top[1:])):
        slab(iron, a, b, inward, -.22, -.17, tuple(z + 1.1 for z in t), tuple(z + 1.16 for z in t))
        for s in (0, .5): q = a + (b - a) * s; z = t[0] + (t[1] - t[0]) * s; slab(iron, q, q + u * .05, inward, -.22, -.17, (z,) * 2, (z + 1.1,) * 2)
    return p


def rails(lines, ties, buffers=False, bed=FLOOR):
    """Tracks on ballast at `bed`."""
    p = Paint(1.15); FLOOR = bed; tie, steel, white = p('#6a5f52', DARK), p('#77706a', DARK), p('#dcd8cc', DARK)
    for line in lines:
        for q0, q1 in zip(line, line[1:]):
            q0, q1 = np.array(q0), np.array(q1); L = np.linalg.norm(q1 - q0); u = (q1 - q0) / L; side = np.array([-u[1], u[0]])
            for s in (-1, 1): slab(steel, q0, q1, side, s * .835 - .04, s * .835 + .04, (FLOOR + .08,) * 2, (FLOOR + .24,) * 2)          # broad gauge, 1.6 m
            if ties: [slab(tie, q0 + u * (t - .12), q0 + u * (t + .12), side, -1.3, 1.3, (FLOOR - .05,) * 2, (FLOOR + .09,) * 2) for t in np.arange(.4, L, .75)]
        if buffers: b, a = line[0]; F.block(white, (b - .35, b, a - 1.3, a + 1.3), FLOOR + .75, FLOOR + 1.15); [F.block(white, (b - .35, b - .05, a + s - .15, a + s + .15), FLOOR - .05, FLOOR + .75) for s in (-.85, .85)]
    return p


def pavement(b1, face):
    """Flinders Street's footpath, carried out over the edge of the cutting to a building whose front stands at `face`, as far east as b1."""
    p = Paint(1.15); m = p('#b5ab9b', DARK); at = np.linspace(END - .5, b1, 2 + int((b1 - END) / 4)); inward = np.array([0, -1.]); top = [z + .1 for z in tops([np.array([max(b, END), N]) for b in at], inward)]
    for a, b, t in zip(at, at[1:], zip(top, top[1:])): slab(m, (b, N), (a, N), inward, .2, N - face + .1, (t[1] - .5, t[0] - .5), t[::-1])
    return p


def pieces(level=None):
    out = []; near = level is None
    def put(models, y0, y1, rises, thin=False):
        for _, _, v, f, _, tint, *c in models:
            if thin and level: v, f = lod.level(v, f, *lod.LEVELS[level])
            if len(f): out.append((np.asarray(v, 'f8'), np.asarray(f).reshape(-1, 3), (int(tint), *(int(q) for q in c[0])), y0, y1, rises))
    M = lambda p: p.models('Federation Square'); early, late = station.FIRST + 1.2, station.LATER + 1.2
    def ballast():
        p = Paint(1.15); m = p('#8f8578', DARK); F.block(m, (END + .3, E - .3, 58.15, N - .32), FLOOR - .1, platforms.BED); return p
    put(M(cutting()), OPENED, DECKED, False); put(M(rails(THROUGH, near)), OPENED, WIDER, False); put(M(rails(THROUGH, near)), GONE, DECKED, False); put(M(ballast()), OPENED, GONE, False); old = platforms.BED
    put(M(rails(LONG, near, True, old)), REOPENED, WIDER, False); put(M(rails(ISLAND(early), near, True, old)), WIDER, LONGER, False); put(M(rails(ISLAND(late), near, True, old)), LONGER, GONE, False); put(M(rails(LAST, near)), GONE, DECKED, False)
    up, down = gate.PARTS[0][:2]
    for b0, b1, spells in ((END, station.LATER, ((OPENED, LONGER), (GONE, up), (down, DECKED))), (station.LATER, gate.P1, ((OPENED, up), (down, DECKED))), (gate.P1, E, ((OPENED, DECKED),))): [put(M(railing(b0, b1)), y0, y1, False) for y0, y1 in spells]
    put(M(pavement(station.LATER, station.N)), LONGER, GONE, False); put(M(pavement(gate.P1, gate.PN + .2)), up, down, False)
    for M_ in (station, platforms, gate):
        for y0, y1, f in M_.PARTS: put(M_.part(f), y0, y1, M_ is not platforms, True)
    put(federation_square(), SQUARE, 0, True, True); return out


LEVELS = (None, 'mid')
