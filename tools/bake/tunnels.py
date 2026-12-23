"""How deep a line's tunnels lie, from published station depths, for a city whose settings give them (TUNNELS in
cities/<id>.py). shapes.py lays a line by it; run directly, it re-lays those lines in a city already baked, whose inputs may
not be at hand:  CITY=sydney python tools/bake/tunnels.py web/public/sydney/city
Between two known places the rails run straight from one level to the other: no source gives the levels between stations.
Needs numpy only."""
import gzip, json, os, sys
import numpy as np
COVER = 9.0      # least depth of the rails below the ground, metres, away from a tunnel's mouth: a tunnel 6 m across under 3 m of ground
MOUTH = 6.0      # their depth just inside a mouth
SLOPE = 0.045    # the steepest the rails go down to keep under a dip in the ground, or from a mouth to COVER
PLATFORM = 90.0  # metres each side of a station's middle that lie level
def chain(p): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.asarray(p, float), axis=0).T))])
def runs(u):
    e = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(u, int), [0]]))); return [(a, b - 1) for a, b in zip(e[::2], e[1::2])]
def levels(p, u, ground, known, reach=250):
    """Rail heights along a line: p its points (east, north), u where it is in tunnel, ground the land's height at each, known
    [(east, north, 'below' or 'level', metres, half length)]: rails that far below the ground, or at that height above the
    sea. A tunnel with no known place in it runs just under the ground. NaN out of a tunnel, and all along a line with no known
    place in any of its tunnels."""
    p, ground = np.asarray(p, float), np.asarray(ground, float); s = chain(p); out = np.full(len(p), np.nan); found = False
    for a, b in runs(u):
        at = []
        for x, n, how, v, half in known:
            d = np.hypot(p[a:b + 1, 0] - x, p[a:b + 1, 1] - n); i = a + int(np.argmin(d))
            if d.min() > reach: continue
            y = ground[i] - v if how == 'below' else v; at += [(max(s[a], s[i] - half), y), (min(s[b], s[i] + half), y)]
        found |= bool(at); at.sort(); q = at
        if not at or at[0][0] > s[a]: q = [(s[a], ground[a] - MOUTH)] + q
        if not at or at[-1][0] < s[b]: q = q + [(s[b], ground[b] - MOUTH)]
        y = np.interp(s[a:b + 1], *np.array(q).T); mouth = np.minimum(s[a:b + 1] - s[a], s[b] - s[a:b + 1])
        top = ground[a:b + 1] - np.minimum(COVER, MOUTH + SLOPE * mouth)
        # where a dip (a river's valley) would leave too little ground over the straight, go under it, easing down and up on either side
        out[a:b + 1] = np.minimum(y, (top[None] + SLOPE * np.abs(s[a:b + 1, None] - s[None, a:b + 1])).min(1))
    return out if found else np.full(len(p), np.nan)
def smooth(s, y, sigma=40.0):
    """y averaged along s, whose points may be unevenly spaced, on a 10 m grid."""
    if s[-1] < 20: return y
    g = np.linspace(0, s[-1], int(s[-1] / 10) + 2); st = g[1]; r = int(3 * sigma / st) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) * st / sigma) ** 2)
    return np.interp(s, g, np.convolve(np.pad(np.interp(g, s, y), r, 'edge'), k / k.sum(), 'valid'))
def known_for(C, fwd, typ):
    """The known places of a type of line, in the local frame, from a city's settings."""
    return [(*(float(v) for v in fwd(lon, lat)), how, m, half) for _, lat, lon, how, m, half in getattr(C, 'TUNNELS', {}).get(typ, [])]
def ground_of(city, meta):
    """The land's height at (east, north), from a baked city's height.bin.gz."""
    b = gzip.open(city + '/height.bin.gz').read(); assert b[:4] == b'LBH2'; w, h = meta['gw'], meta['gh']; n = w * h
    z = np.frombuffer(b, 'u1', n, 4).astype('i4') | (np.frombuffer(b, 'u1', n, 4 + n).astype('i4') << 8); d = ((z >> 1) ^ -(z & 1)).astype('i2').astype('i4')
    H = np.cumsum(np.cumsum(d).astype('i2').astype('i4').reshape(h, w), axis=1).astype('i2') / 16
    def at(x, n):
        fx = np.clip((x - meta['gx0']) / meta['cell'], 0, w - 1.001); fn = np.clip((n - meta['gn0']) / meta['cell'], 0, h - 1.001); i, j = fx.astype(int), fn.astype(int); a, b = fx - i, fn - j
        return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b
    return at
def relay(line, ground, known):
    """A baked line (x, -north, height, flag a point) with its tunnels at levels(). Points in the open within 200 m of a tunnel
    so laid go back to the ground, from which the old rule's plunge had drawn them down; those on decks stay, unless drawn under it."""
    q = np.array(line, float).reshape(-1, 4); p = np.column_stack([q[:, 0], -q[:, 1]]); s, f = chain(p), q[:, 3]; g = ground(*p.T); y = levels(p, f == 1, g, known); new = ~np.isnan(y)
    if not new.any(): return line
    mend = (np.abs(s[:, None] - s[new][None]).min(1) < 200) & ((f == 0) | (f == 2) & (q[:, 2] < g)); z = np.where(new, y, np.where(mend, g + .3, q[:, 2]))
    q[:, 2] = np.where(new | mend, smooth(s, z), q[:, 2]); return [round(float(v), 1) if i % 4 < 3 else int(v) for i, v in enumerate(q.reshape(-1))]
if __name__ == '__main__':
    import subprocess
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from geo import fwd
    from rules import C
    city = sys.argv[1]; meta = json.load(open(city + '/meta.json')); d = json.load(open(city + '/shapes.json')); at = ground_of(city, meta); n = 0
    for r in d['rail'].values():
        k = known_for(C, fwd, r['type'])
        if k: r['lines'] = [relay(l, at, k) for l in r['lines']]; n += len(r['lines'])
    json.dump(d, open(city + '/shapes.json.new', 'w'), separators=(',', ':')); os.replace(city + '/shapes.json.new', city + '/shapes.json'); print('lines laid again', n)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'codec.py'), city], check=True)   # its version, and the packed copies
