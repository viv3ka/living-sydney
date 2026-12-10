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
counted) pulls the links within 1 km along the network toward it, in logs, as strongly as the count's strength (its
weight in the fit by its age, one within a year of the newest count) times exp(-d / 250 m) (`correct`): its own links to
the ratio itself (their basis observed, the count's week, where the strength is one; tied otherwise), the links round it
to the ratio held between a quarter and four and moved toward the count and never past it (basis tied where the counts'
share is at least 0.1). The pulls of several counts blend as odds against the model's one, whatever their order: the
newer and nearer weigh more, and the correction runs on without a jump from one counter to the next. A count's pull on the
links round it fades in with the model under it (`pull_weight`): nothing below one walk (or ride) a weekday at scale one,
its full weight at two; below one the count carries only itself on its own links (`lay`). The model under a count is the
mean of the first two seeds' (parameters.json, model.pullUnder), so that the seeds written take the same pulls (the
orchestrator's round fourteen, 10 December 2026); a week that writes nothing and finds no pair takes its seed's own. A count says how many
pass it, not that every way near it is as far off (the fault of 8 December: a counter on the Captain Cook Bridge's
cycleway, where the routes keep to the shared path beside it, counted 24 times the model, and the shared path was raised
four times to 2,496 a day past a count of 144). A site whose links the model laid nothing on carries its count all the
same, in the shape of the mode's week (`lay`).

Classes. Each link's weekday, Saturday and Sunday shares and its weekend levels were clustered once, on a named bake
(k-means on a sample weighted by volume; `--refit-classes`), a class its members' volume-weighted mean, and the classes are
kept in the repo (KEPT, a file a city): every bake gives each link the nearest kept class, whose week is the named bake's,
and reports how far its links lie from their classes beside how far the named bake's did (`mean_square`). Made afresh on
every bake, a link's class moved with changes far from it (the orchestrator's mend 1 of 9 December 2026). Its tidal value in an hour is how the share heading along a link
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
# A count's pull (the orchestrator's mend 1 on the review of round twelve, 10 December 2026). A count with almost nothing of
# the model under it pulled the links round it as hard as any other, its ratio held at four: Craigend Road's 582 walkers a
# weekday over 0.378 of a walk at scale one moved 3,348 links by 1% or more on one seed, and the other seed, which laid
# none there, made it a count the model missed (`lay`), so 86 links' basis turned on the seed. The model under a count is
# its links' whole weekday at scale one (the sum form, every fitted scale one); below PULL_FROM the count pulls nothing and
# carries only itself on its own links, and its pull on the links round it rises in a straight line to its full weight at
# PULL_FULL.
PULL_FROM, PULL_FULL = 1.0, 2.0
TIED_AT = 0.5          # tied where the counts carry half a link's correction (the orchestrator, 8 December 2026)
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


def reach(net, graph, sites, use):
    """For each site k in `use`, every link within FADE_MAX metres of it along the mode's network (from the nearer end of any
    of its links) and how far, as arrays (site, link, metres, own): a site's links at nought. The metres are the links'
    lengths along the routes' graph, not the routes' cost (the review of c82caf4: the fade ran on cost, which is metres
    only for a walker on the flat). A junction's arms (`junction`) are its links but not its own: a junction's count is
    of the riders through it, which no one arm carries (the review's finding 3)."""
    L = net.length[graph.link].astype(np.float64)
    g = csr_matrix((L, (graph.src, graph.dst)), shape=(graph.n, graph.n)); g = g.maximum(g.T).tocsr()
    K, I, D, O = [], [], [], []
    for k in use:
        mine = np.array(sorted({i for i, _ in sites[k].links}), int)
        dist = dijkstra(g, directed=False, indices=np.unique(np.r_[net.a[mine], net.b[mine]]), min_only=True, limit=FADE_MAX)
        d = np.minimum(dist[net.a], dist[net.b]); d[mine] = 0.0
        i = np.nonzero(np.isfinite(d))[0]
        own = np.isin(i, mine) & (not getattr(sites[k], 'junction', False))
        K.append(np.full(len(i), k)); I.append(i); D.append(d[i]); O.append(own)
    if not K: return np.zeros(0, int), np.zeros(0, int), np.zeros(0), np.zeros(0, bool)
    return np.concatenate(K), np.concatenate(I), np.concatenate(D), np.concatenate(O)


FULL = 1 - 1e-9     # a pull this strong carries a link in full


def alone(day_one):
    """Which counts carry only themselves: those with under PULL_FROM a weekday of the model under them at scale one."""
    return np.asarray(day_one, float) < PULL_FROM


def pull_weight(day_one):
    """How much of its weight a count's pull on the links round it carries, by the model under it (`day_one`: its links'
    whole weekday at scale one): none below PULL_FROM, all from PULL_FULL, in a straight line between."""
    return np.clip((np.asarray(day_one, float) - PULL_FROM) / (PULL_FULL - PULL_FROM), 0.0, 1.0)


def correct(pairs, nl, sites, ratios, strength, weight, pre, prior=None, pull=None):
    """The correction on every link from the counts that reach it (`reach`), whatever their order.

    Each count k pulls a link i toward its ratio, in logs, with a = strength[k] x exp(-d / FADE_M): on its own links the
    ratio itself; round them the ratio held between a quarter and four and moved toward the count and never past it (the
    link's people before, `pre`, times the factor stay on the near side of the count, the site's ratio times the model on
    its links). The pulls blend as odds against the model's one: lr = sum(a/(1-a) t) / (1 + sum(a/(1-a))), so that a lone
    count moves a link by a x its ratio in logs, as one count always did, the newer and nearer weigh more, and the
    correction runs on without a jump from one counter to the next. A count made within a year of the newest carries its
    own links in full (a = 1): they take its ratio, whatever is near (the review of c82caf4: a link touching another counted
    link was carried by both and their logs averaged, so RMIT Building 14, counting 12,993 a weekday, was written 2,895).
    Two counts on one link (which matching no longer gives, `counts.shared`) would each weigh their weight in the fit
    (`weight`, by age, newer more). A link touching a count, or a junction's arm, is round it: pulled, never carried.

    `prior` (nl,; logs), where given, takes the place of the model's one that the pulls blend against: a day no count of
    its own reaches keeps what the counts of another day make of the link (`correct_days`).

    `pull` (sites,), where given, scales each count's pull on the links round it (`pull_weight`); its own links it carries
    as before.

    Returns the factor (nl,), the counts' share of the link's figure (nl,; one where a count carries it in full), the
    count that weighs most on it (nl,; -1 none) and the links that carry a count in full (nl,; their basis observed)."""
    k, i, d, own = pairs
    factor = np.ones(nl) if prior is None else np.exp(prior); share = np.zeros(nl); who = np.full(nl, -1); counted = np.zeros(nl, bool)
    if len(k) == 0: return factor, share, who, counted
    count = np.array([ratios[q] * sum(w * pre[j] for j, w in s.links) if np.isfinite(ratios[q]) else np.nan for q, s in enumerate(sites)])
    l = np.log(ratios[k]); lim = np.log(RATIO_LIMIT)
    t = np.where(own, l, np.clip(l, -lim, lim))
    with np.errstate(divide='ignore', invalid='ignore'):
        g = np.where(pre[i] > 0, np.log(count[k] / pre[i]), np.inf * np.sign(l))
    up = ~own & (t > 0); t[up] = np.minimum(t[up], np.maximum(0.0, g[up]))
    dn = ~own & (t < 0); t[dn] = np.maximum(t[dn], np.minimum(0.0, g[dn]))
    a = strength[k] * np.exp(-d / FADE_M)
    if pull is not None: a = a * np.where(own, 1.0, np.asarray(pull, float)[k])
    full = own & (a >= FULL)               # only a count's own links: a link touching it is round it, however near
    a = np.minimum(a, FULL)
    w = np.where(full, 0.0, a / (1 - a))
    Ws = np.bincount(i, w, nl); share = Ws / (1 + Ws)
    lr = (np.bincount(i, w * t, nl) + (0.0 if prior is None else prior)) / (1 + Ws)
    if full.any():
        fi, fw = i[full], weight[k[full]]
        den = np.bincount(fi, fw, nl); m = den > 0
        lr[m] = np.bincount(fi, fw * t[full], nl)[m] / den[m]; share[m] = 1.0
        counted[i[full & own]] = True
    order = np.lexsort((-np.where(full, np.inf, w), i))
    first = np.unique(i[order], return_index=True)[1]
    who[i[order][first]] = k[order][first]
    return np.exp(lr), share, who, counted


DAY_ORDER = (0, 1, 2)      # weekday, Saturday, Sunday: of two other days as well informed at a link, the earlier lends it


def correct_days(pairs, nl, sites, y3, pm3, strength, weight, pre3, pull=None):
    """The correction for each kind of day (weekday, Saturday, Sunday; the decision of 8 December 2026). A count corrects
    the days it counted, each by its own ratio over that day's counted hours (y3, pm3: (sites, 3)): a weekday count the
    weekdays, a survey's weekend day the weekend. A day no count speaks of at a link keeps the model's shape, scaled by the
    nearest evidence: the link's correction on another day by the counts that do not speak of this one, the day whose such
    counts weigh most on it there (the weekday before the weekend where they weigh alike), which takes the place of the
    model's one that the day's own pulls, if any, blend against. Until 8 December one factor, the count over the model over
    every hour counted, scaled the whole week, and the Harbour Bridge walkway, whose survey counts the weekend as busy as
    the weekday where the model lays an eighth, came out at 2.5 times its weekday count. Until the review of c82caf4 a day
    borrowed from every count of another day, so a count of every day was blended against itself and pulled the links round
    it harder than one of one day (0.70 of its ratio in logs at 200 m, not 0.45). `pull` as for `correct`.

    Returns the factor (nl, 3), the counts' share of the link's figure (nl,; the most of the three days), the count that
    weighs most on it (nl,; the weekday's, else Saturday's, else Sunday's; -1 none) and the links that carry a count in
    full on any day (nl,)."""
    k, i, d, own = pairs
    ratios = np.where(np.isfinite(y3) & (y3 > 0) & (pm3 > 0) & (strength[:, None] > 0), y3 / np.maximum(pm3, 1e-9), np.nan)
    sub = lambda m: (k[m], i[m], d[m], own[m])
    has = np.isfinite(ratios[k]) if len(k) else np.zeros((0, 3), bool)
    factor = np.ones((nl, 3)); share = np.zeros(nl); who = np.full(nl, -1); counted = np.zeros(nl, bool)
    for dd in DAY_ORDER:
        lent, weigh = [], []
        for o in (o for o in DAY_ORDER if o != dd):      # the other days' corrections by the counts that are silent on this one
            f_, s_, _, _ = correct(sub(has[:, o] & ~has[:, dd]), nl, sites, ratios[:, o], strength, weight, pre3[:, o], pull=pull)
            lent.append(np.log(f_)); weigh.append(s_)
        best = np.argmax(np.stack(weigh, 1), axis=1); at = np.arange(nl)
        lr = np.stack(lent, 1)[at, best]; sh = np.stack(weigh, 1)[at, best]
        prior = np.where(sh > 0, lr, 0.0)
        f, sh, w_, c_ = correct(sub(has[:, dd]), nl, sites, ratios[:, dd], strength, weight, pre3[:, dd], prior=prior, pull=pull)
        factor[:, dd] = f; share = np.maximum(share, sh); counted |= c_
        who = np.where(who >= 0, who, w_)
    return factor, share, who, counted


def correction(net, graph, sites, ratios, strength, weight, pre, pull=None):
    """The correction from the sites with a ratio and some strength: `reach`, then `correct`."""
    use = [q for q in range(len(sites)) if np.isfinite(ratios[q]) and strength[q] > 0]
    return correct(reach(net, graph, sites, use), len(net.id), sites, ratios, strength, weight, pre, pull=pull)


def basis(counted, share, pushed=None):
    """The basis bits of links: observed (3) where a count is carried in full, tied (2) where the counts' share of the
    figure is TIED_AT or more, estimated (1) else. A link the bake marks for riders walking their bicycles is never
    observed for riding (the review of c82caf4: sixteen such links said riders walked there "as counted", from counts of
    riders on crossings)."""
    c = counted if pushed is None else counted & ~pushed
    return np.where(c, 3, np.where(share >= TIED_AT, 2, 1))


def lay(sites, known, y, strength, shape, ks):
    """The week laid on the links of each site in `ks`, where the model laid nothing, or under PULL_FROM, and no ratio
    corrects it: the site's count times its strength, in the mode's week `shape` (3 days, 24 hours, 2 ways: every link's
    hours summed), scaled so that the hours it counted (`known`, (sites, 3, 24); its whole weekday where it gives a daily mean only) hold the count.
    A link of weight w in the site carries the count over the sum of its links' weights, as `Table` sets a site against its
    links. A link of two such sites takes their mean. Returns {link: (3, 24, 2)}."""
    acc, n = {}, {}
    for k in ks:
        kn = known[k]; day = shape.sum(2)
        tot = day[kn].sum() if kn.any() else day[0].sum()
        ws = sum(w for _, w in sites[k].links)
        if tot <= 0 or ws <= 0 or not np.isfinite(y[k]): continue
        week = shape * (strength[k] * y[k] / tot / ws)
        for i, _ in sites[k].links:
            acc[i] = acc.get(i, 0.0) + week; n[i] = n.get(i, 0) + 1
    return {i: acc[i] / n[i] for i in acc}


def classes(F, vol, k, seed=7, sample=300000):
    """k-means on links' features F (n, f), weighted by volume through the sample. Returns (centroids, label of each).
    Run only to fit the kept classes afresh (`--refit-classes`); every other bake gives each link the nearest kept class."""
    rng = np.random.default_rng(seed)
    pool = np.nonzero(vol > 0)[0]
    if len(pool) == 0: return np.zeros((1, F.shape[1])), np.zeros(len(F), np.int64)
    p = np.sqrt(vol[pool]); p /= p.sum()
    pick = rng.choice(pool, min(sample, len(pool)), replace=True, p=p)
    k = min(k, len(np.unique(F[pick], axis=0)))
    C, _ = kmeans2(F[pick].astype(np.float64), k, iter=40, minit='++', seed=seed)
    return C, nearest(F, C)[0]


def nearest(F, C):
    """Each link's nearest class among the centroids C, and its squared distance from it: (label, d2)."""
    lab = np.zeros(len(F), np.int64); d2 = np.zeros(len(F)); cc = (C ** 2).sum(1)
    for a in range(0, len(F), 50000):
        f = F[a:a + 50000].astype(np.float64)
        D = cc[None] - 2 * f @ C.T                      # |f - c|^2 less |f|^2, which every class shares
        lab[a:a + 50000] = D.argmin(1); d2[a:a + 50000] = np.maximum(D.min(1) + (f ** 2).sum(1), 0.0)
    return lab, d2


def mean_square(F, vol, C, lab):
    """How far the links' features lie from their classes': the mean of each link's squared distance from its class's
    centroid, weighted as the clustering's sample weighs a link (the root of its volume)."""
    w = np.sqrt(np.maximum(np.asarray(vol, float), 0.0)); C = np.asarray(C, float); s = 0.0
    for a in range(0, len(F), 50000):
        f = F[a:a + 50000].astype(np.float64); s += float((w[a:a + 50000] * ((f - C[lab[a:a + 50000]]) ** 2).sum(1)).sum())
    return s / float(w.sum()) if w.sum() > 0 else 0.0


# The kept classes (the orchestrator's mend 1 on the review of round eight, 9 December 2026): fitted once on a named bake
# and kept in the repo, a file a city; their centroids, and each class as that bake wrote it (its hours, levels and the rest).
KEPT = 'classes.json'


def kept_path(city, root=N.ROOT):
    import os
    return os.path.join(root, 'shared', 'movement', city, KEPT)


def save_kept(city, rec, root=N.ROOT):
    """Write the kept classes: {'fittedOn', 'reason', mode: {'centroids', 'meanSquare', 'classes'}}. A centroid's floats
    are written in full, so that a bake reads back every bit."""
    import json
    out = {k: v for k, v in rec.items() if not isinstance(v, dict) or 'centroids' not in v}
    for m, v in rec.items():
        if isinstance(v, dict) and 'centroids' in v:
            out[m] = {'meanSquare': float(v['meanSquare']), 'centroids': np.asarray(v['centroids'], float).tolist(), 'classes': v['classes']}
    import os
    os.makedirs(os.path.dirname(kept_path(city, root)), exist_ok=True)
    with open(kept_path(city, root), 'w', encoding='utf-8') as f: json.dump(out, f, separators=(',', ':'))


def load_kept(city, root=N.ROOT):
    import json, os
    p = kept_path(city, root)
    if not os.path.exists(p): return None
    with open(p, encoding='utf-8') as f: return json.load(f)


def kept_or_stop(city, root=N.ROOT):
    k = load_kept(city, root)
    if k is None: raise SystemExit(f'{city}: no kept classes ({kept_path(city, root)}): fit them on purpose with --refit-classes REASON')
    return k


def features(H):
    """A link's week as the clustering sees it: weekday, Saturday and Sunday shares (each summing to one) and the weekend
    days' levels against the weekday, in logs (n, 74)."""
    T = H.sum(3).astype(np.float64); tot = T.sum(2)
    sh = T / np.maximum(tot[:, :, None], 1e-9)
    lv = np.log(np.maximum(tot[:, 1:], 1e-3) / np.maximum(tot[:, :1], 1e-3)).clip(-3, 3)
    return np.concatenate([sh.reshape(len(H), 72) * 4, lv * 0.5], 1).astype(np.float32)


def relevel(feats, tot, factor):
    """`features` of the weeks once each kind of day is scaled by its own correction (`factor`, (n, 3); `tot`, (n, 3), the
    days' people before it): the days' shares stand, the weekend's levels move. A link's weekend reaches a visitor only
    through its class, so the class must be chosen on the corrected week: the Harbour Bridge walkway, whose survey counts
    the weekend as busy as the weekday, belongs among links busy at the weekend, not among the model's quiet ones."""
    out = feats.copy(); t = tot * factor
    out[:, 72:] = (np.log(np.maximum(t[:, 1:], 1e-3) / np.maximum(t[:, :1], 1e-3)).clip(-3, 3) * 0.5).astype(np.float32)
    return out


def volume_byte(people):
    return np.clip(np.round(14 * np.log2(1 + np.maximum(people, 0))), 0, 255).astype(np.uint8)


def tide_byte(H):
    a = H[:, 0, AM[0]:AM[1], 0].sum(1); t = H[:, 0, AM[0]:AM[1], :].sum((1, 2))
    share = np.where(t > 0, a / np.maximum(t, 1e-9), 0.5)
    return np.clip(np.round(share * 255), 0, 255).astype(np.uint8), share
