"""The streets the search box finds, for bake.py and for a city already finished.

  python tools/bake/streets.py --geo .geo/melbourne --city web/public/melbourne/city

rewrites `streets` in the finished city's places.json from the OpenStreetMap layers it was baked from, seals it with a new version, and
changes nothing else. It stops if those layers do not give every street the city already lists: they are then not the ones it was baked from."""
import argparse, glob, json, math, os, pickle, subprocess, sys

ROAD, SERVICE, PEDESTRIAN = 5, 6, 7   # osm_extract.py's classes: up to residential streets; lanes and alleys; malls and arcades
NOT_LANES = ('parking_aisle', 'drive-through')   # named for a shop or an aisle's number. A named driveway is mostly a real street

def is_lane(c, svc): return c == PEDESTRIAN or (c == SERVICE and svc not in NOT_LANES)
def streets(roads):
    """[name, x, y] for each street in `roads`, which gives (line, class, name, service), and a lane's bearing in whole degrees after them, which
    is how the page knows to set you down in it and which way to look. A name is listed once in each 2.5 km square, at the
    middle of its longest stretch there; a lane is listed where no larger street of its name is."""
    st, la = {}, {}
    for g, c, name, svc in roads:
        d = st if c <= ROAD else la if is_lane(c, svc) else None
        if not name or d is None: continue
        p = g.interpolate(.5, normalized=True); k = (name, round(p.x / 2500), round(p.y / 2500))
        if k not in d or g.length > d[k][2]: d[k] = (round(p.x), round(p.y), g.length, c, g)
    return [[k[0], v[0], v[1], *([bearing(v[4])] if v[3] > ROAD or k[0].endswith((' Lane', ' Alley')) else [])] for k, v in [*st.items(), *((k, v) for k, v in la.items() if k not in st)]]
def bearing(g):
    """Which way a line runs at its middle, over 6 m, clockwise from north; either way along it is the same."""
    h = min(3, g.length / 2); a, b = (g.interpolate(g.length / 2 + d) for d in (-h, h)); return round(math.degrees(math.atan2(b.x - a.x, b.y - a.y))) % 180
def of_layers(L): return ((r[0], r[1], r[6], r[9]) for r in L['road'] if not r[4])   # those in tunnels are left out, as bake.py does

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--geo', required=True); a.add_argument('--city', required=True); a = a.parse_args()
    f = a.city + '/places.json'; d = json.load(open(f)); new = streets(of_layers(pickle.load(open(a.geo + '/osm/layers.pkl', 'rb'))))
    have = {tuple(s[:3]) for s in d['streets']}; lost = have - {tuple(s[:3]) for s in new}
    if lost: sys.exit(f"{len(lost)} of the city's {len(have)} streets are not in {a.geo}, such as {sorted(lost)[0][0]}: these are not the layers it was baked from. Nothing was changed.")
    if new == d['streets']: print('the streets are as they were; nothing was changed'); return
    print(len(d['streets']), 'streets before,', len(new), 'now'); d['streets'] = new
    import codec
    with open(f + '.part', 'w') as o: json.dump(d, o, separators=(',', ':'))
    os.replace(f + '.part', f); codec.seal(a.city)
    if glob.glob(a.city + '/*.br'): subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brotli-city.mjs'), a.city], check=True)
if __name__ == '__main__': main()
