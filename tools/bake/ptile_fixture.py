"""A fixture of the `p` tile (ptile.py): hand-made links in tile (0, 0), one or more of every kind in the contract's table, to
prove the tile on both sides before the network is baked. Not data: no link here was mapped, counted or modelled, and the
place is no real place.

  .geo/venv/bin/python tools/bake/ptile_fixture.py     writes tests/fixtures/movement/p/0_0.bin.gz and expected.json, and
                                                       pf/0_0.bin.gz and expected-f.json: the same links with section f

tools/bake/tests/test_ptile.py and tests/movement.test.ts read what this writes, and both must find expected.json in it; the
page reads pf's tile as it reads p's, its f ignored, and the bake reads each link's features from it as expected-f.json says.

The scene, in metres east and north of the tile's south-west corner: a residential street (class 5) runs east along north 500
with a footpath each side, inferred on the north and tagged on the south; three crossings join the two sides, signalised,
marked and unmarked (the implied one at a kerb line); riders share the street along its left edge. A primary road (class 2)
runs north along east 150 with a marked bicycle lane. A one-way cycleway, a shared path that crosses a creek on a bridge, a
footway off the bridge where riders walk their bicycles, a path through an underpass, a flight of steps, a mall, a bush
track, and paths that end at a station entrance, a bus stop and a wharf. One link runs out of the tile to the east with its
midpoint inside. One node key is the largest the codec carries.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ptile

OUT = os.path.join(HERE, '..', '..', 'tests', 'fixtures', 'movement')
TOP = ptile.KEY_LIMIT - 1


def P(*pts):
    """(east, height, north) points, as the tile takes them: (east, height, south)."""
    return [(e, h, -n) for e, h, n in pts]


def week(volume, cls, tide, basis, source):
    return {'volume': ptile.volume_code(volume), 'class': cls, 'tide': tide, 'basis': basis, 'source': source}


NONE = week(0, 0, 128, 'representative', 0)
# sources, as movement.json would list them: 0 none, 1 the model, 2 a count
LINKS = [
    # the street's north footpath, inferred by the bake, in two links that meet at the signalised crossing
    dict(id=1, kind='footpath', walk=True, mapped=0, lit=True, sealed=True, beside={'class': 5, 'side': 'left'}, ends=[100, 101],
         line=P((60, 20, 506), (250, 21, 506), (400, 22, 506)), walkWeek=week(400, 1, 150, 'representative', 0), rideWeek=NONE),
    dict(id=2, kind='footpath', walk=True, mapped=0, lit=True, sealed=True, beside={'class': 5, 'side': 'left'}, ends=[101, 102],
         line=P((400, 22, 506), (600, 23, 506), (800, 24, 506)), walkWeek=week(400, 1, 150, 'estimated', 1), rideWeek=NONE),
    # the south footpath, from the street's sidewalk=both tag
    dict(id=3, kind='footpath', walk=True, mapped=1, lit=True, sealed=True, width=1.8, beside={'class': 5, 'side': 'right'}, ends=[110, 111],
         line=P((60, 20, 494), (400, 22, 494)), walkWeek=week(950, 2, 110, 'tied', 2), rideWeek=NONE),
    dict(id=4, kind='footpath', walk=True, mapped=2, lit=True, sealed=True, width=2.4, beside={'class': 5, 'side': 'right'}, ends=[111, 112],
         line=P((400, 22, 494), (800, 24, 494)), walkWeek=week(1930, 2, 96, 'observed', 2), rideWeek=NONE),
    # the three crossings of the street
    dict(id=5, kind='crossing', walk=True, mapped=2, lit=True, sealed=True, crossing='signalised', ends=[101, 111],
         line=P((400, 22, 506), (400, 22, 494)), walkWeek=week(300, 1, 128, 'estimated', 1), rideWeek=NONE),
    dict(id=6, kind='crossing', walk=True, ride=False, mapped=2, lit=True, sealed=True, crossing='marked', ends=[120, 121],
         line=P((600, 23, 506), (600, 23, 494)), walkWeek=week(120, 1, 128, 'estimated', 1), rideWeek=NONE),
    dict(id=7, kind='crossing', walk=True, mapped=0, lit=True, sealed=True, crossing='unmarked', ends=[102, 112],
         line=P((800, 24, 506), (800, 24, 494)), walkWeek=week(40, 1, 128, 'representative', 0), rideWeek=NONE),
    # riders in traffic along the street's left edge, eastbound
    dict(id=8, kind='street', ride=True, oneway=True, mapped=0, lit=True, sealed=True, beside={'class': 5, 'side': 'left'}, ends=[130, 131],
         line=P((60, 20, 498), (450, 22, 498)), walkWeek=NONE, rideWeek=week(60, 3, 200, 'representative', 0)),
    # a marked lane on the primary road, northbound
    dict(id=9, kind='lane', ride=True, oneway=True, mapped=1, lit=True, sealed=True, width=1.5, beside={'class': 2, 'side': 'left'}, ends=[140, 141],
         line=P((154, 18, 100), (154, 19, 300), (154, 20, 480)), walkWeek=NONE, rideWeek=week(700, 4, 230, 'tied', 2)),
    # a one-way separated cycleway
    dict(id=10, kind='cycleway', ride=True, oneway=True, mapped=2, lit=True, sealed=True, width=1.5, ends=[150, 151],
         line=P((160, 19, 520), (160, 21, 700), (170, 23, 850)), walkWeek=NONE, rideWeek=week(1464, 4, 40, 'observed', 2)),
    # a shared path that climbs to a footbridge over a creek: the bridge is a link of its own, on the deck, and meets the path
    # at one point (one key and one place: a node)
    dict(id=11, kind='shared', walk=True, ride=True, mapped=2, lit=True, sealed=True, width=3.0, ends=[160, 161],
         line=P((300, 12, 300), (340, 13, 260), (380, 14.5, 240)), walkWeek=week(800, 5, 128, 'estimated', 1), rideWeek=week(500, 5, 128, 'estimated', 1)),
    dict(id=12, kind='shared', walk=True, ride=True, mapped=2, lit=True, sealed=True, bridge=True, width=3.0, grade=0, ends=[161, 162],
         line=P((380, 14.5, 240), (420, 14.5, 240)), walkWeek=week(800, 5, 128, 'estimated', 1), rideWeek=week(500, 5, 128, 'estimated', 1)),
    # a path through an underpass below the primary road
    dict(id=13, kind='path', walk=True, ride=True, mapped=2, lit=True, sealed=True, tunnel=True, ends=[170, 171],
         line=P((120, 14, 380), (150, 13, 380), (180, 14, 380)), walkWeek=week(150, 5, 128, 'representative', 0), rideWeek=week(30, 5, 128, 'representative', 0)),
    # a flight of steps up a cliff: eight metres in twenty
    dict(id=14, kind='steps', walk=True, mapped=2, lit=False, sealed=True, ends=[180, 181],
         line=P((500, 24, 600), (500, 32, 620)), walkWeek=week(200, 6, 70, 'estimated', 1), rideWeek=NONE),
    # a pedestrian mall, and a line across a square
    dict(id=15, kind='mall', walk=True, mapped=2, lit=True, sealed=True, width=20.0, ends=[190, 191],
         line=P((550, 25, 700), (700, 25, 700)), walkWeek=week(30000, 7, 128, 'observed', 2), rideWeek=NONE),
    # an unsealed, unlit bush track, winding
    dict(id=16, kind='track', walk=True, ride=True, mapped=2, lit=False, sealed=False, ends=[200, 201],
         line=P((620, 40, 900), (640, 42, 920), (665, 45, 930), (690, 47, 925), (710, 50, 940)), walkWeek=week(25, 8, 128, 'representative', 0), rideWeek=week(5, 8, 128, 'representative', 0)),
    # paths that end at a station entrance, a bus stop and a wharf
    dict(id=17, kind='path', walk=True, mapped=2, lit=True, sealed=True, ends=[210, 211], nodes=[None, 'station'],
         line=P((450, 22, 506), (450, 22, 560)), walkWeek=week(5000, 9, 20, 'estimated', 1), rideWeek=NONE),
    dict(id=18, kind='footpath', walk=True, mapped=2, lit=True, sealed=True, beside={'class': 2, 'side': 'right'}, ends=[220, 221], nodes=['stop', None],
         line=P((146, 18, 120), (146, 19, 260)), walkWeek=week(260, 9, 200, 'estimated', 1), rideWeek=NONE),
    dict(id=19, kind='path', walk=True, mapped=2, lit=True, sealed=True, ends=[230, TOP], nodes=[None, 'wharf'],
         line=P((850, 3, 80), (900, 1, 40), (920, 1, 20)), walkWeek=week(700, 9, 40, 'estimated', 1), rideWeek=NONE),
    # a short footway off the end of the footbridge, where riders walk their bicycles to the next riding link
    dict(id=20, kind='path', walk=True, ride=True, push=True, mapped=2, lit=True, sealed=True, width=2.0, ends=[162, 240],
         line=P((420, 14.5, 240), (432, 14.5, 236)), walkWeek=week(300, 5, 128, 'estimated', 1), rideWeek=NONE),
    # a footpath of the street's that runs on into the next tile to the east, its midpoint still in this one
    dict(id=TOP, kind='footpath', walk=True, mapped=0, lit=True, sealed=True, beside={'class': 5, 'side': 'left'}, ends=[102, 0],
         line=P((800, 24, 506), (1180, 26, 506)), walkWeek=week(400, 1, 150, 'representative', 0), rideWeek=NONE),
]


def features(i, k):
    """Hand-made walkability features for the i-th link (section f), every value of each field among them."""
    road = k['beside']['class'] if k.get('beside') else (None if i % 3 == 0 else i % 7)
    return {'setback': None if road is None else [0.0, 0.5, 2.5, 11.5, 127.0][i % 5], 'road': road,
            'speed': None if road is None else ptile.SPEEDS[i % len(ptile.SPEEDS)], 'lanes': None if road is None or i % 4 == 0 else 1 + i % 7,
            'left': ptile.FRONTS[i % len(ptile.FRONTS)], 'right': ptile.FRONTS[(i * 3 + 1) % len(ptile.FRONTS)],
            'surface': ptile.SURFACES[i % len(ptile.SURFACES)], 'canopy': (i % 16) / 15, 'own': i % 2 == 1}


LINKS_F = [dict(k, features=features(i, k)) for i, k in enumerate(LINKS)]


def main():
    for sub, links, name in (('p', LINKS, 'expected.json'), ('pf', LINKS_F, 'expected-f.json')):
        d = os.path.join(OUT, sub); os.makedirs(d, exist_ok=True)
        ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, links)
        got = ptile.unpack(os.path.join(d, '0_0.bin.gz'))
        with open(os.path.join(OUT, name), 'w') as f:   # a link a line, so that a change shows as the link it changes
            f.write('{"made": "tools/bake/ptile_fixture.py, from hand-made links: not data", "tile": [0, 0], "links": [\n')
            f.write(',\n'.join(json.dumps(k, ensure_ascii=False) for k in got) + '\n]}\n')
        print(len(got), 'links written to', os.path.relpath(d))


if __name__ == '__main__': main()
