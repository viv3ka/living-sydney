"""Each link's week from the components' loads and the fitted scales (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2, and
workstream M, step 5): people each way in every hour of a weekday, a Saturday and a Sunday; corrected toward the counts
near them; then the four bytes a link and mode carries: volume, class, tide, basis and source.

Hours. A cells or pairs component puts scale[band] x load x weight[day, hour] on a link, its weight the share of its day in
the hour (a weekend day's times its level). Both ways alike, except work and school, whose trips go out from home before
noon and come back after (`outback`). A stops component puts, for the band's alightings, scale[band] x load x the stops'
share of the band's alightings in the hour, away from the stop; and the same for boardings, toward it.

The log form, where it is kept, gives each band's total on a link; the sum form's hours inside the band are scaled to it.

Correction. At every site whose count the fit would take (fit.strength: not counted in part or on too few days, not a
counter that was not counting, not a bike shed or the check) the ratio of the count to the model (over the hours it
counted) is applied, in logs, times the count's strength (its weight in the fit by its age, one within a year of the newest
count): to its own links (their basis observed, the count's week, where the strength is one; tied otherwise) and to links
round it, fading as exp(-d / 250 m) along the network to nothing at 1 km, held between a quarter and four (basis tied where
the weight is at least 0.1). Where two
sites reach a link, the nearer decides. A link round a site is moved toward the site's count and never past it (`toward`):
a count says how many pass it, not that every way near it is as far off (the fault of 8 December: a counter on the Captain
Cook Bridge's cycleway, where the routes keep to the shared path beside it, counted 24 times the model, and the shared path
was raised four times to 2,496 a day past a count of 144).

Classes. Each link's weekday, Saturday and Sunday shares and its weekend levels are clustered (k-means on a sample weighted
by volume); a class is its members' volume-weighted mean. Its tidal value in an hour is how the share heading along a link
in that hour follows the share in the morning peak, over its members (the slope of one on the other), so that the page's
0.5 + (tide - 0.5) x tidal[hour] gives the hour's split.
"""
import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from . import network as N
from .trips import BANDS, BAND_KEYS

FADE_M, FADE_MAX = 250.0, 1000.0
RATIO_LIMIT = 4.0
TIED_AT = 0.1
AM = (6, 10)          # the tide's hours: 6 to 10 am on a weekday


def band_of(day, h):
    if day == 1: return BAND_KEYS.index('saturday')
    if day == 2: return BAND_KEYS.index('sunday')
    for b, (h0, h1) in BANDS.items():
        if h0 <= h < h1: return BAND_KEYS.index(b)


BAND_OF = np.array([[band_of(d, h) for h in range(24)] for d in range(3)])


def hourly(idx, comps, loads, infos, scales, profiles, parts=False):
    """People along and against each link of idx in every hour: (n, 3, 24, 2) float32, and with parts=True also each
    component's share of the weekday hours {key: (n, 24)} (for children, daylight and the weather row)."""
    n = len(idx); out = np.zeros((n, 3, 24, 2), np.float32); part = {}
    fitted = [c for c in comps if not c.fixed]
    for c in comps:
        L = np.asarray(loads[c.key][idx], np.float32); info = infos[c.key]
        s = np.ones(len(BAND_KEYS)) if c.fixed else scales[:, fitted.index(c)]
        mine = np.zeros((n, 3, 24, 2), np.float32)
        if c.kind == 'stops':
            for d in range(3):
                for b in set(BAND_OF[d]):
                    hs = np.nonzero(BAND_OF[d] == b)[0]; bk = BAND_KEYS[b]
                    for what, flip in (('alight', False), ('board', True)):
                        prof = profiles[c.cls][what][d][hs]; tot = prof.sum()
                        w = (prof / tot) if tot > 0 else np.full(len(hs), 1 / len(hs))
                        col = info['columns'].index(f'{bk}.{what}')
                        a, g = (L[:, 1, col], L[:, 0, col]) if flip else (L[:, 0, col], L[:, 1, col])
                        mine[:, d, hs, 0] += s[b] * w[None] * a[:, None]; mine[:, d, hs, 1] += s[b] * w[None] * g[:, None]
        else:
            W = c.hour_weights() * s[BAND_OF]           # (3, 24)
            a, g = L[:, 0, 0], L[:, 1, 0]
            if c.tidal == 'outback':
                am = np.arange(24) < 12
                for d in range(3):
                    mine[:, d, :, 0] = W[d][None] * np.where(am[None], a[:, None], g[:, None])
                    mine[:, d, :, 1] = W[d][None] * np.where(am[None], g[:, None], a[:, None])
            else:
                both = (a + g) / 2
                mine[:, :, :, 0] = W[None] * both[:, None, None]; mine[:, :, :, 1] = mine[:, :, :, 0]
        out += mine
        if parts: part[c.key] = mine[:, 0].sum(2)
    return (out, part) if parts else out


def band_totals(H):
    """(n, bands): people both ways in each band, from hours (n, 3, 24, 2)."""
    T = H.sum(3); out = np.zeros((len(H), len(BAND_KEYS)), np.float64)
    for d in range(3):
        for h in range(24): out[:, BAND_OF[d, h]] += T[:, d, h]
    return out


def to_log_form(H, idx, comps, loads, infos, logfit, profiles):
    """Scale each band's hours so the band's total is the log form's: exp(a + b_held log(1 + held) + sum b log(1 + X))."""
    fitted = [c for c in comps if not c.fixed]; n = len(idx)
    held = np.zeros((n, len(BAND_KEYS))); X = np.zeros((n, len(BAND_KEYS), len(fitted)))
    for c in comps:
        L = np.asarray(loads[c.key][idx], np.float64); info = infos[c.key]
        for bi, b in enumerate(BAND_KEYS):
            if c.kind == 'stops':
                v = L[:, :, info['columns'].index(f'{b}.alight')].sum(1) + L[:, :, info['columns'].index(f'{b}.board')].sum(1)
            else:
                d = 0 if b in BANDS else (1 if b == 'saturday' else 2)
                hs = np.arange(*BANDS[b]) if b in BANDS else np.arange(24)
                v = L[:, :, 0].sum(1) * c.hour_weights()[d][hs].sum()
            if c.fixed: held[:, bi] += v
            else: X[:, bi, fitted.index(c)] = v
    T = band_totals(H); H = H.copy()
    for bi in range(len(BAND_KEYS)):
        co = logfit[bi]
        if co is None: continue
        tgt = np.exp(co[0] + co[1] * np.log1p(held[:, bi]) + np.log1p(X[:, bi]) @ co[2:])
        f = np.where(T[:, bi] > 0, tgt / np.maximum(T[:, bi], 1e-9), 0)
        for d in range(3):
            hs = BAND_OF[d] == bi
            if hs.any(): H[:, d, hs] *= f[:, None, None].astype(np.float32)
    return H


def site_ratios(T, P):
    """Each site's count over the model at it, over the hours it counted (weekday bands; else its daily mean against the
    model's whole weekday): (ratio, has)."""
    y, p = T.weekday(*P)
    r = np.where(np.isfinite(y) & (y > 0) & (p > 0), y / np.maximum(p, 1e-9), np.nan)
    return r


def fade(net, graph, sites, ratios, strength=None):
    """For every link: the log-ratio applied (n,), the weight of the fade (n,), and the site that decides (n, -1 none).
    The distance is along the mode's network from the nearest end of any of a site's links; the weight is the site's
    strength (fit.strength: its weight in the fit by its age; one if not given) times the fade, its own links the strength."""
    strength = np.ones(len(ratios)) if strength is None else np.asarray(strength, float)
    use = [k for k, r in enumerate(ratios) if np.isfinite(r) and strength[k] > 0]
    nl = len(net.id); lr = np.zeros(nl); wt = np.zeros(nl); who = np.full(nl, -1)
    if not use: return lr, wt, who
    src = []; owner = []
    for k in use:
        for i, w in sites[k].links: src += [net.a[i], net.b[i]]; owner += [k, k]
    src = np.array(src); owner = np.array(owner)
    g = csr_matrix((graph.cost, (graph.src, graph.dst)), shape=(graph.n, graph.n))
    g = g.maximum(g.T)
    dist, pred, sources = dijkstra(g, directed=False, indices=np.unique(src), min_only=True, limit=FADE_MAX, return_predecessors=True)
    first = {}
    for s_, o_ in zip(src, owner): first.setdefault(int(s_), o_)
    da, db = dist[net.a], dist[net.b]; d = np.minimum(da, db)
    sa = np.where(da <= db, sources[net.a], sources[net.b])
    ok = np.isfinite(d) & (sa >= 0)
    who[ok] = np.array([first.get(int(x), -1) for x in sa[ok]])
    lim = np.log(RATIO_LIMIT)
    logr = np.log(np.array([ratios[k] if k >= 0 and np.isfinite(ratios[k]) else 1.0 for k in range(len(ratios))]))
    has = who >= 0
    wt[has] = strength[who[has]] * np.exp(-d[has] / FADE_M); lr[has] = np.clip(logr[who[has]], -lim, lim)
    # a site's own links: the count, in full where its strength is one
    for k in use:
        for i, w in sites[k].links: lr[i] = logr[k]; wt[i] = strength[k]; who[i] = k
    return lr, wt, who


def toward(factor, who, own, pre, sites, ratios):
    """The correction's factor on each link (n,), moved toward the deciding site's count and never past it. `pre` is each
    link's weekday people before the correction (n,); a site's count a weekday is its ratio times the model on its links.
    A site's own links keep their factor (the count in full)."""
    f = factor.copy()
    count = np.full(len(sites), np.nan)
    for k, s in enumerate(sites):
        if np.isfinite(ratios[k]): count[k] = ratios[k] * sum(w * pre[i] for i, w in s.links)
    i = np.nonzero((who >= 0) & ~own & (pre > 0))[0]
    c = count[who[i]]; ok = np.isfinite(c); i, c = i[ok], c[ok]
    reach = c / pre[i]
    up = f[i] > 1; f[i[up]] = np.minimum(f[i[up]], np.maximum(1.0, reach[up]))
    dn = f[i] < 1; f[i[dn]] = np.maximum(f[i[dn]], np.minimum(1.0, reach[dn]))
    return f


def classes(F, vol, k, seed=7, sample=300000):
    """k-means on links' features F (n, f), weighted by volume through the sample. Returns (centroids, label of each)."""
    rng = np.random.default_rng(seed)
    pool = np.nonzero(vol > 0)[0]
    if len(pool) == 0: return np.zeros((1, F.shape[1])), np.zeros(len(F), np.int64)
    p = np.sqrt(vol[pool]); p /= p.sum()
    pick = rng.choice(pool, min(sample, len(pool)), replace=True, p=p)
    k = min(k, len(np.unique(F[pick], axis=0)))
    C, _ = kmeans2(F[pick].astype(np.float64), k, iter=40, minit='++', seed=seed)
    lab = np.zeros(len(F), np.int64); cc = (C ** 2).sum(1)
    for a in range(0, len(F), 50000):
        f = F[a:a + 50000].astype(np.float64)
        lab[a:a + 50000] = (cc[None] - 2 * f @ C.T).argmin(1)      # |f - c|^2 less |f|^2, which every class shares
    return C, lab


def features(H):
    """A link's week as the clustering sees it: weekday, Saturday and Sunday shares (each summing to one) and the weekend
    days' levels against the weekday, in logs (n, 74)."""
    T = H.sum(3).astype(np.float64); tot = T.sum(2)
    sh = T / np.maximum(tot[:, :, None], 1e-9)
    lv = np.log(np.maximum(tot[:, 1:], 1e-3) / np.maximum(tot[:, :1], 1e-3)).clip(-3, 3)
    return np.concatenate([sh.reshape(len(H), 72) * 4, lv * 0.5], 1).astype(np.float32)


def volume_byte(people):
    return np.clip(np.round(14 * np.log2(1 + np.maximum(people, 0))), 0, 255).astype(np.uint8)


def tide_byte(H):
    a = H[:, 0, AM[0]:AM[1], 0].sum(1); t = H[:, 0, AM[0]:AM[1], :].sum((1, 2))
    share = np.where(t > 0, a / np.maximum(t, 1e-9), 0.5)
    return np.clip(np.round(share * 255), 0, 255).astype(np.uint8), share
