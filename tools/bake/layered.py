"""Geowiki records laid on the bake's junctions (docs/geowiki-tool/RECORDS.md): a record's numbers name a junction's arms
and corners; a fit (traced.py) holds the same numbers in its own frame, the through road's stations. This module turns one
into the other, finds the junction a record is for, and layers the records: the fit file, or nothing, then the corrections,
then the proposals, each key's value the last layer's that sets it.

An arm is named by the compass point it leaves the junction toward (n, ne, ... or, where two arms share one of the eight,
nne, ene, ...), and a record carries what each name stood for when it was made: the street and its bearing. A corner is
named by the two arms either side of it, clockwise: in "se-s" the kerb turns from the se arm round to the s arm. Names
and a record's arms say how OpenStreetMap draws the junction (an arm's bearing is its centreline's, leaving the node), so
they stay as they are whatever the numbers say; `<arm>.bearing` is the street as built.

  <arm>.left, <arm>.right      the kerb's distance from the arm's centreline, to the left and right looking out along it
  <arm>.bearing                a side street's bearing, degrees from north
  <arm>.at                     where a side street's axis meets the through road: metres from the node along it, positive
                               toward the through arm on the side street's right
  <arm>.length                 how far a side street's fitted surface runs out
  <a>-<b>.radius               the kerb return's radius at the corner between arms a and b
  <arm>.islandK.from, .to      a raised island along the through road: metres out along that arm from the node,
  <arm>.islandK.width, .offset   its width, and its centre's distance to the arm's left of the centreline

Pure: bake.py hands in the junctions (junctions.build), the fits (traced.load) and the records (records.for_bake).
"""
import math
import numpy as np
import shapely
import traced

POINTS8 = ('n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw')
POINTS16 = ('n', 'nne', 'ne', 'ene', 'e', 'ese', 'se', 'sse', 's', 'ssw', 'sw', 'wsw', 'w', 'wnw', 'nw', 'nnw')
MATCH = 30.0     # degrees: a record's arm is the junction's arm of its street whose bearing is this near
NEAR = traced.FIND   # metres: a record is for the junction this near its point
MOVED = 30.0     # metres: or, if none is, for the one this near that has every arm the record names
SPREAD = 25.0    # metres: the ground a fit changes reaches this far past its kerbs (the casing, a ribbon's end)
SIDE_KEYS = ('bearing', 'left', 'right', 'at')


def compass(b, pts): return pts[int(round((b % 360) / (360 / len(pts)))) % len(pts)]
def off(a, b): return abs((a - b + 180) % 360 - 180)
def bearing(arm): return (90 - math.degrees(arm.th)) % 360
def out(b): return np.array([math.sin(math.radians(b)), math.cos(math.radians(b))])


def names(bearings):
    """Each arm's name from its bearing: a point of eight, of sixteen where two share one, and a digit where two still do."""
    ids = [compass(b, POINTS8) for b in bearings]
    if len(set(ids)) < len(ids): ids = [compass(b, POINTS16) for b in bearings]
    seen = {}
    for k in sorted(range(len(ids)), key=lambda k: bearings[k] % 360):
        n = seen[ids[k]] = seen.get(ids[k], 0) + 1
        if n > 1: ids[k] += str(n)
    return ids


class Frame:
    """A fit's arms on junction j: the through road's two (A, the way its stations rise, and B) and the side streets, by
    name, with their streets and bearings, and the corners between them."""

    def __init__(f, j, toward, sides):
        """sides: [(street, bearing)] in the fit's order, each bearing OpenStreetMap's: the arms are named, matched and put
        in order as the map draws them, whatever a fit or a record measures."""
        f.j, f.toward = j, toward
        pts, s = traced.axis(j, toward); f.pts, f.s = pts, s
        A, B = (j.arms[n] for n in j.through)
        if off(bearing(A), toward) > off(bearing(B), toward): A, B = B, A
        f.street = [A.name, B.name] + [n for n, _ in sides]
        f.bearing = [bearing(A), bearing(B)] + [b for _, b in sides]
        f.ids = names(f.bearing)
        f.A, f.B = f.ids[0], f.ids[1]
        f.sides = f.ids[2:]
        cw = sorted(range(len(f.ids)), key=lambda k: f.bearing[k])
        # each side street's neighbours: the arm counter-clockwise of it (on its left looking out) and clockwise (its right)
        f.nbr = {f.ids[k]: (f.ids[cw[(i - 1) % len(cw)]], f.ids[cw[(i + 1) % len(cw)]]) for i, k in enumerate(cw) if k >= 2}

    def arms(f):
        return {i: {'street': n, 'bearing': round(b, 2)} for i, n, b in zip(f.ids, f.street, f.bearing)}

    def right_is_A(f, side_bearing):
        """Whether the through arm on a side street's right, looking out along it, is A."""
        u, a = out(side_bearing), out(f.bearing[0])
        return float(u[0] * a[1] - u[1] * a[0]) < 0

    def mouths(f, sides):
        """Whether a side street meets the through road on its left (of the way stations rise), and on its right."""
        lefts = [float(np.dot(traced._along(f.pts, f.s, np.array([float(sd['at'])]))[1][0], out(sd['bearing']))) > 0 for sd in sides]
        return any(lefts), any(not l for l in lefts)

    @staticmethod
    def of_fit(doc, j):
        """The frame of a fit: each side street is the arm of its name nearest its measured bearing, as the map draws it."""
        rest = [q for n, q in enumerate(j.arms) if n not in j.through]
        def osm(sd):
            c = [q for q in rest if q.name.lower() == sd.get('name', '').lower()]
            return bearing(min(c, key=lambda q: off(bearing(q), sd['bearing']))) if c else sd['bearing']
        return Frame(j, doc['through'].get('toward', 0.0), [(sd.get('name', ''), osm(sd)) for sd in doc.get('sides', [])])

    def params(f, doc):
        """A fit -> {key: value}."""
        T, P = doc['through'], {}
        left, right = f.mouths(doc.get('sides', []))
        P[f.A + '.left'] = T['left_ahead'] if left and 'left_ahead' in T else T['left']
        P[f.A + '.right'] = T['right_ahead'] if right and 'right_ahead' in T else T['right']
        P[f.B + '.right'], P[f.B + '.left'] = T['left'], T['right']
        for x, sd in zip(f.sides, doc.get('sides', [])):
            P[x + '.bearing'] = sd['bearing']; P[x + '.left'] = P[x + '.right'] = sd['width'] / 2
            P[x + '.at'] = sd['at'] if f.right_is_A(sd['bearing']) else -sd['at']
            if sd.get('length'): P[x + '.length'] = sd['length']
            r = sd.get('radius') or {}; ln, rn = f.nbr[x]
            if 'left' in r: P[f'{ln}-{x}.radius'] = r['left']
            if 'right' in r: P[f'{x}-{rn}.radius'] = r['right']
        count = {}
        for i in doc.get('islands', []):
            onA = float(i['from']) + float(i['to']) >= 0; arm = f.A if onA else f.B; k = count[arm] = count.get(arm, 0) + 1; sg = 1 if onA else -1
            P[f'{arm}.island{k}.from'], P[f'{arm}.island{k}.to'] = sg * i['from'], sg * i['to']
            P[f'{arm}.island{k}.width'] = i['width']; P[f'{arm}.island{k}.offset'] = sg * i.get('offset', 0.0)
        return P

    def fit(f, P, base=None, name='', highway=None):
        """{key: value} -> a fit, keeping of `base` (the fit file, if any) what no key says: its tapers, its name, its frame.
        Raises ValueError naming a key that is missing or that this fit cannot place."""
        base = base or {}
        T0 = dict(base.get('through', {})); sides0 = base.get('sides', [])
        need = [f.A + '.left', f.A + '.right', f.B + '.left', f.B + '.right'] + [f'{x}.{k}' for x in f.sides for k in SIDE_KEYS]
        miss = [k for k in need if k not in P]
        if miss: raise ValueError('these numbers are missing: ' + ', '.join(miss))
        known = set(need) | {f'{x}.length' for x in f.sides} | {f'{f.nbr[x][0]}-{x}.radius' for x in f.sides} | {f'{x}-{f.nbr[x][1]}.radius' for x in f.sides}
        for k in P:
            if k in known or '.island' in k and k.split('.')[0] in (f.A, f.B): continue
            raise ValueError(f'"{k}" is not a number this junction\'s fit has')
        sides = []
        for n, (x, street) in enumerate(zip(f.sides, f.street[2:])):
            sd = {'name': sides0[n].get('name', street) if n < len(sides0) else street}
            l, r = P[x + '.left'], P[x + '.right']; b = P[x + '.bearing']
            at = P[x + '.at'] if f.right_is_A(b) else -P[x + '.at']
            if l != r:      # kerbs not even about the axis: the strip is l + r wide about an axis moved (l - r) / 2 to its left
                p, nrm = traced._along(f.pts, f.s, np.array([float(at)])); t = np.array([nrm[0][1], -nrm[0][0]])
                k = float(np.dot(t, np.array([-out(b)[1], out(b)[0]])))
                if abs(k) < 0.2: raise ValueError(f'{x}: runs too nearly along the through road for kerbs uneven about its axis')
                at = at + (l - r) / 2 / k
            sd.update(at=at, bearing=b, width=l + r)
            if x + '.length' in P: sd['length'] = P[x + '.length']
            rad = {}
            for side, key in (('left', f'{f.nbr[x][0]}-{x}.radius'), ('right', f'{x}-{f.nbr[x][1]}.radius')):
                if key in P: rad[side] = P[key]
            sd['radius'] = rad
            sides.append(sd)
        left, right = f.mouths(sides)
        T = {k: v for k, v in T0.items() if k not in ('left', 'right', 'left_ahead', 'right_ahead')}
        T['toward'] = f.toward
        T['left'], T['right'] = P[f.B + '.right'], P[f.B + '.left']
        for side, key in (('left', f.A + '.left'), ('right', f.A + '.right')):
            mouth = left if side == 'left' else right
            if mouth and (P[key] != T[side] or side + '_ahead' in T0): T[side + '_ahead'] = P[key]
            elif P[key] != T[side]: raise ValueError(f'{f.A}.{side} and {f.B}.{"right" if side == "left" else "left"} are one kerb here, with no side street between: give them one value')
        islands = []
        for arm, sg in ((f.A, 1), (f.B, -1)):
            for k in range(1, 10):
                p = f'{arm}.island{k}.'
                if p + 'from' not in P: continue
                islands.append({'from': sg * P[p + 'from'], 'to': sg * P[p + 'to'], 'width': P[p + 'width'], 'offset': sg * P.get(p + 'offset', 0.0)})
        doc = {'name': base.get('name') or name, 'highway': base.get('highway') or highway, 'through': T, 'sides': sides, 'islands': islands}
        return doc


def scratch(j, arms):
    """A frame for a junction with no fit, from a record's arms: the side streets are the arms that are not the through
    road's; the stations rise toward the through arm on the first side street's right."""
    through = [j.arms[n] for n in j.through]
    sides = [(a['street'], a['bearing']) for a in arms.values()
             if not any(a['street'].lower() == t.name.lower() and off(a['bearing'], bearing(t)) < MATCH for t in through)]
    if not sides: raise ValueError('the record names no side street')
    sides.sort(key=lambda s: s[1])
    u = out(sides[0][1]); right = [t for t in through if float(u[0] * out(bearing(t))[1] - u[1] * out(bearing(t))[0]) < 0]
    return Frame(j, bearing((right or through)[0]), sides)


def translate(rec, frame):
    """A record's keys in the frame's names: each arm it names is the frame's arm of the same street nearest its bearing,
    within MATCH. Raises ValueError for an arm the frame has no match for."""
    m = {}
    for rid, a in rec['junction']['arms'].items():
        c = [(off(a['bearing'], b), i) for i, n, b in zip(frame.ids, frame.street, frame.bearing) if n.lower() == a['street'].lower() and off(a['bearing'], b) < MATCH]
        if not c: raise ValueError(f'arm {rid}: no arm of {a["street"]} within {MATCH:.0f}° of {a["bearing"]}° here')
        m[rid] = min(c)[1]
    out_ = {}
    for k, v in rec['set'].items():
        head, rest = k.split('.', 1)
        head = '-'.join(m[p] for p in head.split('-'))
        out_[head + '.' + rest] = v
    return out_


def has_arms(j, arms):
    """Whether junction j has an arm of each street a record names, near its bearing."""
    return all(any(a['street'].lower() == q.name.lower() and off(a['bearing'], bearing(q)) < MATCH for q in j.arms) for a in arms.values())


def find(J, rec, fwd):
    """The junction a record is for, and how it was found: ('here' | 'moved', junction, metres) or ('lost', None, reason)."""
    p = np.array([float(v) for v in fwd(*rec['junction']['at'])])
    near = sorted(((math.hypot(*(j.p - p)), k) for k, j in enumerate(J.list) if j.kind == 'priority' and math.hypot(*(j.p - p)) < MOVED))
    arms = rec['junction']['arms']
    for d, k in near:
        j = J.list[k]
        if d < NEAR and has_arms(j, arms): return 'here', j, d
    for d, k in near:
        j = J.list[k]
        if has_arms(j, arms): return 'moved', j, d
    if near and near[0][0] < NEAR: return 'lost', None, 'the junction there no longer has every arm the record names'
    return 'lost', None, f'no junction of these streets within {MOVED:.0f} m'


def layer(J, fits, recs, fwd, ways=None):
    """Lay records on the fits. Returns (fits, report): the fits with each junction a record changed made again from the
    layered numbers, and for each record what became of it, with the ground it changes (`region`, in the bake's metres).
    ways: the OpenStreetMap way id of each road junctions.build had, to note where a junction's ways have changed."""
    fits = list(fits); report = []
    groups = {}
    for rec in recs:
        how, j, d = find(J, rec, fwd)
        if j is None: report.append({'id': rec['id'], 'kind': rec['kind'], 'status': 'lost', 'why': d}); continue
        key = id(j); groups.setdefault(key, (j, []))[1].append((rec, how, d))
    for j, items in groups.values():
        k0 = next((k for k, f in enumerate(fits) if isinstance(f, traced.Fit) and math.hypot(*(j.p - f.node)) < traced.FIND), None)
        base = getattr(fits[k0], 'doc', None) if k0 is not None else None
        folded = set(base.get('records', [])) if base else set()
        try: frame = Frame.of_fit(base, j) if base else scratch(j, items[0][0]['junction']['arms'])
        except ValueError as e:
            report += [{'id': r['id'], 'kind': r['kind'], 'status': 'lost', 'why': str(e)} for r, _, _ in items]; continue
        P = frame.params(base) if base else {}
        done = []
        for rec, how, d in items:
            entry = {'id': rec['id'], 'kind': rec['kind'], 'status': 'in base' if rec['id'] in folded else how, 'junction': rec['junction']['name'], 'arms': frame.arms()}
            if how == 'moved': entry['moved'] = round(d, 1)
            if ways is not None and rec['junction'].get('osm', {}).get('ways'):
                have = {ways[seg[0]] for a in j.arms for seg in a.segs if seg[0] < len(ways)}
                if not have & set(rec['junction']['osm']['ways']): entry['note'] = 'its ways have changed in OpenStreetMap'
            if rec['id'] not in folded:
                try: P.update(translate(rec, frame))
                except ValueError as e: entry.update(status='lost', why=str(e)); report.append(entry); continue
            done.append(entry); report.append(entry)
        if not any(e['status'] in ('here', 'moved') for e in done): continue
        cl = min(j.arms[n].cl for n in j.through)
        try: doc = frame.fit(P, base, name=items[0][0]['junction']['name'], highway=next((k for k, v in traced.CLASS.items() if v == cl), 'residential'))
        except ValueError as e:
            for e_ in done: e_.update(status='lost', why=str(e))
            continue
        f = traced.Fit(); f.name, f.node, f.cl = doc['name'], np.array(j.p, dtype=float), traced.CLASS.get(doc['highway'], 5)
        f.through, f.sides, f.islands = doc['through'], doc['sides'], doc['islands']; f.doc = doc
        old = traced.fitted(fits[k0], j).surface.buffer(traced.MARGIN) if k0 is not None else shapely.Point(j.p).buffer(1.0)
        new = traced.fitted(f, j).surface.buffer(traced.MARGIN)
        region = shapely.union_all([old, new]).buffer(SPREAD)
        for e in done: e['region'] = region; e['fit'] = doc
        if k0 is not None: fits[k0] = f
        else: fits.append(f)
    return fits, report


def tiles(region, size):
    """The tiles (tx, ty) a region touches."""
    x0, y0, x1, y1 = region.bounds
    return [(tx, ty) for tx in range(math.floor(x0 / size), math.floor(x1 / size) + 1) for ty in range(math.floor(y0 / size), math.floor(y1 / size) + 1)
            if region.intersects(shapely.box(tx * size, ty * size, (tx + 1) * size, (ty + 1) * size))]
