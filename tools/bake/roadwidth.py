"""A road's carriageway as the ground draws it (bake.py): its width kerb to kerb, its lanes, and whether it is one-way. Shared
with shapes.py, which sets a bus in the kerbside lane of the road it runs on."""
import re

# a lane's width by road class (geo's ROAD: 0 motorway ... 5 residential, 6 service, 7 pedestrian, 8 path, 9 track)
WIDTH = {0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4}
DEFL = {0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1}
def lanes(s, d):
    try: return max(1, min(8, int(float(s.split(';')[0]))))
    except Exception: return d
def width_tag(v):
    try: return float(re.sub(r'\s*m$', '', v.strip()))
    except Exception: return None
def carriageway(c, link, ln, ow, svc, hw, x):
    """(width in metres, one-way, lanes) of one OpenStreetMap road: c its class, link a _link, ln its lanes tag, ow its oneway
    tag, svc its service tag, hw its highway tag, x its other tags (width)."""
    one = ow in ('yes', '1', '-1')
    d = 1 if link else (DEFL[c] if (not one or c in (0,)) else max(1, DEFL[c] - (1 if c > 3 else 0)))
    n = lanes(ln, d); w = n * WIDTH[c]
    if c == 5: w = max(w, 5.0 if one else 7.2) ; w += 1.8 if not one else 2.2
    if c in (2, 3, 4) and not link: w += 1.5
    if c == 0 or c == 1: w += 2.2
    if c == 6: w = 3.2 if svc in ('driveway', 'parking_aisle', 'alley', 'drive-through') else 4.4
    if c == 8: w = 2.4 if hw in ('cycleway',) else 1.8
    if c == 7: w = 5
    # the carriageway's width where OpenStreetMap has it (kerb to kerb), unless it is not a carriageway's
    wt = width_tag(x.get('width', ''))
    if c <= 5 and wt and max(3.0, n * 2.5) <= wt <= 40: w = wt
    return w, one, n
