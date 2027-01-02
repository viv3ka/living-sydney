"""What every city's plans need (ahead_<id>.py): a plain podium and tower where only the lot and number of floors are known, and the later of two designs."""
import numpy as np
import shapely

PODIUM, PLATE = 14., 1100.        # metres; square metres, about the middle tower the City of Melbourne has drawn


def from_lot(lot, floors, nth, of, storey, plate=PLATE):
    """Podium and tower on a lot, as [(polygon, metres up at its top)]; `nth` of several on the same one, side by side along it."""
    lot = max(shapely.get_parts(lot), key=lambda g: g.area) if lot.geom_type != 'Polygon' else lot; lot = shapely.Polygon(lot.exterior)
    R = np.array(shapely.minimum_rotated_rectangle(lot).exterior.coords)[:4]; u, v = R[1] - R[0], R[3] - R[0]
    if np.hypot(*u) < np.hypot(*v): R = np.roll(R, -1, 0); u, v = R[1] - R[0], R[3] - R[0]
    if of > 1: a, b = R[0] + u * nth / of, R[0] + u * (nth + 1) / of; lot = shapely.intersection(lot, shapely.Polygon([a, b, b + v, a + v])); lot = max(shapely.get_parts(lot), key=lambda g: g.area)
    def within(g, most):       # drawn in evenly until no broader; a lot much too big takes a block in the lot's own direction instead
        if g.area <= most: return g
        if g.area > most * 5:
            c, e, f = np.array(g.representative_point().coords[0]), u / np.hypot(*u), v / np.hypot(*v); s = most ** .5 / 2
            q = shapely.intersection(g, shapely.Polygon([c + e * s * i + f * s * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])); return max(shapely.get_parts(q), key=lambda p: p.area)
        d = 0.
        while True:
            q = g.buffer(-(d + .5), join_style='mitre')
            if q.is_empty: return g
            q = max(shapely.get_parts(q), key=lambda p: p.area); d += .5
            if q.area <= most: return q
    h = max(floors, 1) * storey
    if h <= PODIUM * 2: return [(within(lot, plate * 3), h)]
    pod = within(lot, plate * 2.5); return [(pod, PODIUM), (within(pod, plate), h)]


def latest(out, rank, place):
    """Of designs for the same ground the one with the highest rank, which says what it would replace. `place`: plans of one permit at one place go
    together when part of them is replaced; None keeps the rest."""
    keep, past = [], set(); WORD = {'building': 'being built', 'approved': 'approved', 'applied': 'applied for'}
    for p in sorted(out, key=rank, reverse=True):
        g = shapely.union_all([q[0] for q in p['parts']]); p['ground'] = g
        over = next((q for q in keep if q['permit'] != p['permit'] and q['ground'].intersects(g) and q['ground'].intersection(g).area > .5 * min(g.area, q['ground'].area)), None)
        if not over: keep.append(p); continue
        if p['permit'] and place(p): past.add((p['permit'], place(p)))
        if over['lot'] and not p['lot'] and abs(over['floors'] - p['floors']) <= .1 * over['floors']: over.update(parts=p['parts'], ground=g, lot=False)       # the same building, drawn for the earlier permit
        if over['status'] != 'building': over.setdefault('earlier', []).append(f"{p['floors']} floors, {p['stage'].split(',')[0].lower() if p.get('stage') else WORD[p['status']]}" + (f" ({p['permit']})" if p['permit'] else ''))
    keep = [p for p in keep if p['status'] == 'building' or (p['permit'], place(p)) not in past]      # the rest of a design goes with the part that was replaced
    print(len(out) - len(keep), 'left out for a later design of the same ground'); return keep
