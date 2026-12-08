"""Which links are written `observed`, and with what (the review of c82caf4, finding 2; docs/active-travel/handoff-model.md).

A link with a count on it is written with that count for the days it counted, whatever is near (`week.correct`). The page
shows a link's hour as its weekday volume times its class's share of the day in that hour (a weekend day's times the class's
level), and says of an observed link "as ... counted here". So a link is written observed only if the page's weekday hours
at its site come within WITHIN (25%) of the counted hours in nine of ten (SHARE) of the hours with MIN_HOUR (20) or more
people counted, on every kind of day it counted (weekday, Saturday, Sunday; a weekend the source does not split stands for
both), each link's volume as the page reads it back, rounded to its byte (the second review: three sites passed only
before rounding, and a Saturday was more than 25% off at 6% of Melbourne's walking sites). Where the classes the
clustering made cannot give that, the counted site gets a class of its own from its
counted profile, while there is room under 256 classes; where there is not, sites alike share one; a site its class still
fails is written `tied`.

The review found the page's hour within 25% of the counted hour in a third of hours, and within two in 70 to 74%: the
classes are clusters of the model's weeks, and a counted link took the class of its model week, not of its count.

For each counted site, in order:
1. its links keep the classes the clustering gave them, their volumes scaled so that the page's hours over the hours it
   counted on a weekday hold its count; if that passes, done;
2. else every class of the mode is tried for all its links, each with its volume so scaled, and the one that passes with
   the most weekday hours within 25% taken (then the most weekend hours, then the least error in logs);
3. else it waits for a class of its own (`own_classes`), made from its counted hours on each day it counted, and the
   model's corrected hours, scaled to the count, for the hours and days it did not.
A site that gives only daily means (the State's counters) has no hours to test the page's against, and is written `tied`.
A site with hours but none of MIN_HOUR or more passes on its day's count (a quiet path: no hour can be told within 25%).
"""
import numpy as np
from scipy.cluster.vq import kmeans2

WITHIN, SHARE, MIN_HOUR = 0.25, 0.9, 20.0
DAYS = ('weekday', 'saturday', 'sunday')


def page_day(V, c, d=0):
    """The page's hours of day d (0 weekday, 1 Saturday, 2 Sunday) on a link of weekday volume V and class c."""
    lv = 1.0 if d == 0 else float(c['level'][DAYS[d]])
    return V * lv * np.asarray(c[DAYS[d]], float)


def judge(y, p):
    """The page's hours p against the counted y (NaN where not counted), on the hours of MIN_HOUR or more: (passes,
    hours tested, hours within WITHIN)."""
    m = np.isfinite(y) & (y >= MIN_HOUR)
    n = int(m.sum()); ok = int((np.abs(p[m] - y[m]) <= WITHIN * y[m]).sum())
    return (n == 0 or ok >= SHARE * n - 1e-9), n, ok


def written(V):
    """A weekday volume as the page reads it back: rounded to its byte (week.volume_byte)."""
    b = np.clip(np.round(14 * np.log2(1 + np.maximum(np.asarray(V, float), 0))), 0, 255)
    return 2 ** (b / 14.0) - 1


def judge_days(y, Vs, cls):
    """The page's hours against the counted ones on each kind of day the count speaks of, each link at its volume as
    written in its class (cls: a class for each link, or one for them all). Returns (passes on every such day, weekday
    (tested, within), weekend (tested, within))."""
    Vw = written(Vs); cl = cls if isinstance(cls, list) else [cls] * len(Vw)
    res = []
    for d in range(3):
        if not np.isfinite(y[d]).any(): res.append((True, 0, 0)); continue
        res.append(judge(y[d], sum(page_day(v, c, d) for v, c in zip(Vw, cl))))
    return all(r[0] for r in res), res[0][1:], (res[1][1] + res[2][1], res[1][2] + res[2][2])


def log_error(y, p):
    m = np.isfinite(y) & (y >= MIN_HOUR)
    return float(np.abs(np.log(np.maximum(p[m], 1e-9) / y[m])).sum()) if m.any() else 0.0


def scaled(y0, shares):
    """The weekday volume that makes the page's hours over the counted hours (y0 finite) hold their count."""
    k = np.isfinite(y0); s = float(np.sum(shares[k]))
    return float(np.nansum(y0) / s) if s > 0 else 0.0


def split(V, vol):
    """A site's weekday volume V shared among its links as the corrected model shares it (evenly where it lays none)."""
    vol = np.maximum(np.asarray(vol, float), 0.0)
    return V * vol / vol.sum() if vol.sum() > 0 else np.full(len(vol), V / max(len(vol), 1))


def try_classes(y, links_cls, vol, classes):
    """Steps 1 and 2 for one site: y (3, 24) its counted hours, links_cls its links' classes (dicts), vol their corrected
    weekday volumes, classes the mode's classes [(global index, dict)]. Returns (how, class index or None for 'kept', the
    links' volumes, weekday (tested, within), weekend (tested, within)) or None if no class passes."""
    pk = sum(page_day(1.0, c) * v for c, v in zip(links_cls, split(1.0, vol)))       # step 1: each link its own class
    Vs = split(scaled(y[0], pk), vol)
    ok, wd, we = judge_days(y, Vs, list(links_cls))
    if ok: return 'kept', None, Vs, wd, we
    best = None
    for gi, c in classes:                                                              # step 2: one class for them all
        s = np.asarray(c['weekday'], float); V = scaled(y[0], s); Vs = split(V, vol)
        ok, wd, we = judge_days(y, Vs, c)
        if not ok: continue
        key = (wd[1], we[1], -log_error(y[0], V * s), -gi)
        if best is None or key > best[0]: best = (key, gi, Vs, wd, we)
    if best is None: return None
    _, gi, Vs, wd, we = best
    return 'reclassed', gi, Vs, wd, we


def profile(y, H):
    """A counted site's week (3, 24) for a class of its own: its counted hours where it counted them; elsewhere on a day it
    counted, the model's corrected hours scaled to that day's count over its counted hours; on a day it did not count, the
    model's corrected hours (H, (3, 24), its links summed)."""
    out = np.array(H, float)
    for d in range(3):
        k = np.isfinite(y[d])
        if not k.any(): continue
        m = float(H[d][k].sum()); f = float(np.nansum(y[d])) / m if m > 0 else 0.0
        out[d] = np.where(k, y[d], H[d] * f)
        if m <= 0 and (~k).any(): out[d][~k] = 0.0
    return np.maximum(out, 0.0)


def class_from(P, base):
    """A class from week profiles P (n, 3, 24), each weighing alike: their shares averaged, their levels averaged in logs.
    The other fields (tidal, daylight, weather, children, scooter) are its first member's original class's (`base`)."""
    tot = P.sum(2); sh = P / np.maximum(tot[:, :, None], 1e-12)
    c = {k: v for k, v in base.items() if k not in ('key', 'weekday', 'saturday', 'sunday', 'level')}
    for d, name in enumerate(DAYS):
        x = sh[:, d].mean(0); x = x / x.sum() if x.sum() > 0 else np.full(24, 1 / 24)
        c[name] = np.round(x, 5).tolist()
    lv = lambda d: float(np.exp(np.mean(np.log(np.maximum(tot[:, d], 1e-9) / np.maximum(tot[:, 0], 1e-9)))))
    c['level'] = {'saturday': round(lv(1), 4), 'sunday': round(lv(2), 4)}
    return c


def features(P):
    tot = P.sum(2); sh = P / np.maximum(tot[:, :, None], 1e-12)
    lv = np.log(np.maximum(tot[:, 1:], 1e-9) / np.maximum(tot[:, :1], 1e-9)).clip(-3, 3)
    return np.concatenate([sh.reshape(len(P), 72) * 4, lv * 0.5], 1)


def own_classes(waiting, room, seed=7):
    """Step 3. waiting: [{'y': (3, 24), 'H': (3, 24), 'vol', 'base': class dict, 'mode'}], room: classes that may be added.
    Groups the sites into at most `room` classes (each its own while there is room; else k-means on their profiles, mode
    by mode in proportion to their number), and judges each site by its group's class. Returns (new classes [dict],
    for each site (group index or None if it still fails, its links' volumes, weekday (tested, within)))."""
    if not waiting or room <= 0: return [], [(None, None, None)] * len(waiting)
    P = np.stack([profile(w['y'], w['H']) for w in waiting])
    modes = sorted(set(w['mode'] for w in waiting)); groups = np.zeros(len(waiting), int); new = []
    left = room
    for mi, m in enumerate(modes):
        ix = np.nonzero([w['mode'] == m for w in waiting])[0]
        k = len(ix) if len(waiting) <= room else max(1, min(len(ix), int(round(room * len(ix) / len(waiting)))))
        k = min(k, left - (len(modes) - mi - 1)) if mi < len(modes) - 1 else min(k, left)
        if k >= len(ix): lab = np.arange(len(ix))
        else:
            F = features(P[ix]); k = min(k, len(np.unique(F, axis=0)))
            _, lab = kmeans2(F, k, iter=40, minit='++', seed=seed)
            lab = np.unique(lab, return_inverse=True)[1]
        for g in range(lab.max() + 1):
            mem = ix[lab == g]
            if not len(mem): continue
            groups[mem] = len(new); new.append(class_from(P[mem], waiting[mem[0]]['base']))
        left -= int(lab.max()) + 1
    out = []
    for q, w in enumerate(waiting):
        c = new[groups[q]]; s = np.asarray(c['weekday'], float); V = scaled(w['y'][0], s) if np.isfinite(w['y'][0]).any() else float(P[q, 0].sum())
        ok, wd, _ = judge_days(w['y'], split(V, w['vol']), c)
        out.append((groups[q] if ok else None, split(V, w['vol']), wd))
    return new, out
