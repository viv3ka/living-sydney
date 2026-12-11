"""Which links are written `observed`, and with what (the review of c82caf4, finding 2; docs/active-travel/handoff-model.md).

A link with a count on it is written with that count for the days it counted, whatever is near (`week.correct`). The page
shows a link's hour as its weekday volume times its class's share of the day in that hour (a weekend day's times the class's
level), and says of an observed link "as ... counted here". So a link is written observed only if the page's weekday hours
at its site come within WITHIN (25%) of the counted hours in nine of ten (SHARE) of the hours with MIN_HOUR (20) or more
people counted, and none lies beyond BEYOND (40%: the orchestrator's round eleven, 9 December 2026, when RMIT Building
14 was written observed with an hour beyond it), on every kind of day it counted (weekday, Saturday, Sunday; a weekend
the source does not split stands for both), each link's volume as the page reads it back, rounded to its byte (the
second review: three sites passed only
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
   model's corrected hours, scaled to the count, for the hours and days it did not. Where there is less room under 256
   than there are waiting sites, the sites that share a class are found from every counted site's counts, waiting or
   not, the closest first, and two join only if the class they share holds each member's count within JOIN_WITHIN before
   rounding, until the groups with a waiting member fit the room (`groups_of`): which sites wait turns on the model's classes and so on the draw, and k-means over the waiting
   sites alone made a different grouping on each seed, ten of Melbourne's links observed on one seed and tied on the
   other (the review of 21d9ced).
A site that gives only daily means (the State's counters) has no hours to test the page's against, and is written `tied`.
A day counted with no hour of MIN_HOUR or more (a quiet path: no hour can be told within 25%) is judged on its total: the
page's over the hours counted within 25% of the count's.
"""
import numpy as np

WITHIN, SHARE, MIN_HOUR = 0.25, 0.9, 20.0
BEYOND = 0.4                          # and no tested hour further than this from its count
ROUNDING = 2 ** (0.5 / 14) - 1        # a byte's half step (week.volume_byte): the most rounding moves a link's volume
JOIN_WITHIN = WITHIN - 2 * ROUNDING   # a class two sites share holds each within this before rounding, so within WITHIN as written
JOIN_BEYOND = BEYOND - 2 * ROUNDING   # and none beyond this, so none beyond BEYOND as written
DAYS = ('weekday', 'saturday', 'sunday')


def page_day(V, c, d=0):
    """The page's hours of day d (0 weekday, 1 Saturday, 2 Sunday) on a link of weekday volume V and class c."""
    lv = 1.0 if d == 0 else float(c['level'][DAYS[d]])
    return V * lv * np.asarray(c[DAYS[d]], float)


def judge(y, p, within=WITHIN, beyond=BEYOND):
    """The page's hours p against the counted y (NaN where not counted), on the hours of MIN_HOUR or more: (passes,
    hours tested, hours within `within`). It passes where nine in ten (SHARE) lie within `within` and none beyond `beyond`.
    A day counted with no such hour (a quiet one) passes if the page's total over the hours counted lies within `within`
    of the count's (the orchestrator's mend 3, 9 December 2026: it passed untested, and five of Melbourne's sites were
    written observed with a weekend day more than 25% from their count)."""
    m = np.isfinite(y) & (y >= MIN_HOUR)
    off = np.abs(np.asarray(p, float)[m] - y[m]); n = int(m.sum()); ok = int((off <= within * y[m]).sum())
    if n == 0:
        k = np.isfinite(y); ty = float(y[k].sum()); tp = float(np.asarray(p, float)[k].sum())
        return (not k.any() or abs(tp - ty) <= within * ty + 1e-9), 0, 0
    return bool(ok >= SHARE * n - 1e-9 and not (off > beyond * y[m] + 1e-9).any()), n, ok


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


def counted_distance(y, c):
    """How far class c lies from a site's counted hours y (3, 24; NaN where nobody counted), on those hours alone: on each
    kind of day with two or more hours counted, the class's shares of those hours against the count's, weighed as the
    clustering weighs shares (four times: week.features); and on each weekend day counted with the weekday, the class's
    weekend day over its weekday, each summed over the hours counted on it and the weekend's times its level, against the
    count's, as half the log (features' weight, clipped at three), the ratio that decides whether a weekday's volume holds
    the weekend's count. None where the hours tell no class from another: one hour on one kind of day, or none above
    nought (round twenty-one, item 3)."""
    tot, n = 0.0, 0
    for d in range(3):
        k = np.isfinite(y[d]); yk = y[d][k]
        if k.sum() < 2 or yk.sum() <= 0: continue
        sk = np.asarray(c[DAYS[d]], float)[k]; b = sk / sk.sum() if sk.sum() > 0 else np.full(len(sk), 1.0 / len(sk))
        tot += float(((4.0 * (yk / yk.sum() - b)) ** 2).sum()); n += 1
    k0 = np.isfinite(y[0])
    for d in (1, 2):
        kd = np.isfinite(y[d])
        if not (k0.any() and kd.any()): continue
        y0, yd = float(y[0][k0].sum()), float(y[d][kd].sum())
        s0 = float(np.asarray(c['weekday'], float)[k0].sum()); sd = float(c['level'][DAYS[d]]) * float(np.asarray(c[DAYS[d]], float)[kd].sum())
        if min(y0, yd) <= 0: continue
        r = lambda a, b: float(np.clip(np.log(max(a, 1e-9) / max(b, 1e-9)), -3, 3))
        tot += (0.5 * (r(yd, y0) - r(sd, s0))) ** 2; n += 1
    return tot if n else None


def nearest_class(y, classes):
    """The class of `classes` ([(index, class dict)], the mode's kept classes) nearest a site's counted hours
    (counted_distance), the lower index on a tie; None where its hours tell none apart. It depends on the counts and the
    kept classes alone, so every seed gives a site the same (round twenty-one, item 3)."""
    d = [(x, gi) for gi, c in classes if (x := counted_distance(y, c)) is not None]
    return min(d)[1] if d else None


def bases(waiting, classes, every=None):
    """The class each waiting site's class of its own takes its tidal, daylight, weather, children and scooter from
    (class_from's `base`): the kept class nearest its counted hours (nearest_class); for a site whose hours tell none apart,
    the kept class nearest most often among the counted sites of its mode and source (`every`, else the waiting), the
    lower index on a tie, else the mode's first. Returns [(index, how)], how 'counted hours' or 'its source's'."""
    pool = every if every is not None else waiting
    near = {}
    for e in pool:
        g = nearest_class(e['y'], classes)
        if g is not None: near.setdefault((e['mode'], e.get('src')), []).append(g)
    out = []
    for w in waiting:
        g = nearest_class(w['y'], classes)
        if g is not None: out.append((g, 'counted hours')); continue
        got = near.get((w['mode'], w.get('src'))) or []
        out.append((min(set(got), key=lambda x: (-got.count(x), x)) if got else classes[0][0], "its source's"))
    return out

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


def site_volume(y, p, c):
    """A site's weekday volume in class c: scaled to its weekday count over the hours it counted; its profile's (p, (3,
    24)) weekday where it counted no weekday hour."""
    s = np.asarray(c['weekday'], float)
    return scaled(y[0], s) if np.isfinite(y[0]).any() else float(p[0].sum())


def holds(y, p, c, within=None):
    """Whether class c holds a site's counted hours y on every kind of day counted, before rounding, within `within`
    (JOIN_WITHIN if None) and none beyond JOIN_BEYOND."""
    within = JOIN_WITHIN if within is None else within; V = site_volume(y, p, c)
    return all(judge(y[d], page_day(V, c, d), within, JOIN_BEYOND)[0] for d in range(3) if np.isfinite(y[d]).any())


def groups_of(every, room, need=None):
    """The sites that share a class, from every counted site's profile (`every`: [{'y', 'H', 'mode'}]), at most `room`
    groups that need a class (a group needs one if a member does, `need`, each site's flag; every site if None): each its
    own while there is room; else the closest pairs of one mode and one kind, in a park or not (`park`, model.observe;
    the orchestrator's decision on round twenty-one, plan f1841c9), by their profiles (`features`; ties by their order) join
    while the class their groups would share holds every member (`holds`), then, if there is still too little room, the
    closest join all the same; they stop as soon as the groups that need a class fit the room (the orchestrator's mend 3,
    9 December 2026: counted over every site's group, the joins went on past what the room asked). Returns (each site's
    group, labelled by its first member, and the profiles)."""
    n = len(every); P = np.stack([profile(e['y'], e['H']) for e in every]) if n else np.zeros((0, 3, 24))
    root = list(range(n)); mem = {q: [q] for q in range(n)}
    needs = {q: bool(v) for q, v in enumerate([True] * n if need is None else need)}
    count = sum(needs.values())
    if count > room:
        F = features(P); mode = np.array([e['mode'] for e in every], object); park = np.array([bool(e.get('park')) for e in every])
        i, j = np.triu_indices(n, 1); same = (mode[i] == mode[j]) & (park[i] == park[j]); i, j = i[same], j[same]
        d = np.sqrt(((F[i] - F[j]) ** 2).sum(1)); o = np.lexsort((j, i, d)); i, j = i[o], j[o]
        for strict in (True, False):
            for a, b in zip(i.tolist(), j.tolist()):
                if count <= room: break
                ra, rb = root[a], root[b]
                if ra == rb: continue
                m = sorted(mem[ra] + mem[rb])
                if strict:
                    c = class_from(P[m], {})
                    if not all(holds(every[q]['y'], P[q], c) for q in m): continue
                r, gone = min(ra, rb), max(ra, rb)
                for q in mem[gone]: root[q] = r
                count -= int(needs[ra] and needs[rb]); needs[r] = needs[ra] or needs[rb]
                mem[r] = m; del mem[gone]; del needs[gone]
    return np.array(root, int), P


def own_classes(waiting, room, every=None, took=None):
    """Step 3. waiting: [{'y': (3, 24), 'H': (3, 24), 'vol', 'base': class dict, 'mode', 'key'}], room: classes that may
    be added, every: each counted site with hours, waiting or not ({'y', 'H', 'mode', 'key'}; the waiting alone if None).
    The sites that share a class are found from every one's counts (`groups_of`); each group with a waiting member gets
    a class from all its members' profiles, its other fields from the first waiting member's base (`bases`) but its
    weather row from that member's `weather` where it has one (model.observe: recreation's in a park), and each waiting
    site is judged by its group's class as written. Returns (new classes [dict], for each waiting site (its
    class's index or None if it fails, its links' volumes, weekday (tested, within))); `took`, a list, gets each new
    class's {base, how, site, park, weather}: the base's key, how it was found, the waiting site it was found for, whether
    that site is in a park and the class's weather row."""
    if not waiting or room <= 0: return [], [(None, None, None)] * len(waiting)
    if every is None: every = [dict(w, key=q) for q, w in enumerate(waiting)]; keys = list(range(len(waiting)))
    else: keys = [w['key'] for w in waiting]
    at = {e['key']: q for q, e in enumerate(every)}; wk = set(keys)
    lab, P = groups_of(every, room, need=[e['key'] in wk for e in every])
    new, of, out = [], {}, []
    for w, key in zip(waiting, keys):
        q = at[key]; g = int(lab[q])
        if g not in of:
            if len(new) >= room: out.append((None, None, None)); continue
            of[g] = len(new); new.append(class_from(P[lab == g], w['base']) | ({'weather': w['weather']} if w.get('weather') else {}))
            if took is not None: took.append({'base': w['base'].get('key'), 'how': w.get('baseHow'), 'site': w.get('name'),
                                              'park': bool(w.get('park')), 'weather': new[-1].get('weather')})
        c = new[of[g]]; V = site_volume(w['y'], P[q], c)
        ok, wd, _ = judge_days(w['y'], split(V, w['vol']), c)
        out.append((of[g] if ok else None, split(V, w['vol']), wd))
    return new, out


# The measure the orchestrator asked for with mend 3 (9 December 2026): each site written observed as the page reads it
# back, and how many would be written tied under each of two rules (the second, nine in ten and none beyond 40%, the rule
# since round eleven, so its count is nought).


def as_written(name, src, y, Vw, cl):
    """A site written observed: on each kind of day counted, the page's hours (its links at their volumes as written, Vw,
    in their classes, cl) against the counted hours of MIN_HOUR or more: [tested, within WITHIN, beyond BEYOND, the worst
    hour's departure |page - count| / count (None where none is tested)]; and the worst over the days."""
    days = {}
    for d in range(3):
        if not np.isfinite(y[d]).any(): continue
        p = sum(page_day(v, c, d) for v, c in zip(Vw, cl)); m = np.isfinite(y[d]) & (y[d] >= MIN_HOUR)
        r = np.abs(p[m] - y[d][m]) / y[d][m]
        days[DAYS[d]] = [int(m.sum()), int((r <= WITHIN).sum()), int((r > BEYOND).sum()), round(float(r.max()), 4) if m.any() else None]
    w = [v[3] for v in days.values() if v[3] is not None]
    return {'name': name, 'src': src, 'days': days, 'worst': max(w) if w else None}


def observed_measure(rows):
    """Over the sites written observed (as_written's rows): the worst tested hour of each (median, nine in ten, the most),
    and how many would be written tied were the rule every tested hour within 25%, or nine in ten within 25% on each day
    counted and none beyond 40%. The rows, the worst first."""
    w = np.array([r['worst'] for r in rows if r['worst'] is not None], float)
    every = sum(1 for r in rows if any(v[1] < v[0] for v in r['days'].values()))
    nine = sum(1 for r in rows if any(v[1] < SHARE * v[0] - 1e-9 or v[2] > 0 for v in r['days'].values()))
    return {'sites': len(rows), 'withAnHourTested': int(len(w)),
            'worstHour': {'median': round(float(np.median(w)), 4), 'nineInTen': round(float(np.percentile(w, 90)), 4), 'most': round(float(w.max()), 4)} if len(w) else None,
            'wouldBeTied': {'everyHourWithin25': every, 'nineInTenNoneBeyond40': nine},
            'list': sorted(rows, key=lambda r: (r['worst'] is None, -(r['worst'] or 0.0)))}
