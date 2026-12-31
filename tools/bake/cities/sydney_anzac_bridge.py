"""The Anzac Bridge over Johnstons Bay, between Pyrmont and Glebe Island (Roads and Traffic Authority, opened 1995 as the Glebe
Island Bridge, renamed 1998): what no footprint holds, hand-built as painted pieces (cities/painted.py). The bake draws the
road deck itself from OpenStreetMap's carriageways and lifts it to the heights DECKS in cities/sydney.py gives (deck_profile()
here is the profile this model was built to, offered for that list); so this file builds the two towers, the 128 stays, the
flags on the towers, the piers under the ends of the side spans and the two bronze soldiers at the western end.

What it is: a cable-stayed concrete bridge of three spans, 140, 345 and 140 m, 805 m long with its approaches, the deck 32.2 m
wide (eight lanes and, on the north side, a raised shared path). Each tower is a reinforced concrete diamond drawn out tall:
two legs rise from one pile cap at the shore, spread to their widest just under the deck, where a cross-beam carries it, pass
either side of the deck and lean in to meet 35 m below the top, from where a single mast, tapering, carries the stays'
anchorages. Its faces across the bridge carry a pale tiled panel between plain concrete margins, the panel's foot cut off at
the corners over the opening between the legs. Two planes of stays, one along each edge of the deck, leave the mast's two
edges on each face: sixteen forestays and sixteen backstays in each plane at each tower, in a semi-fan (anchored up a 27 m
height of mast, not at one point). Thin ties were later strung between the stays of each fan to stop them galloping. An
Australian flag flies on the eastern tower and a New Zealand flag on the western one.

Sources
  OpenStreetMap (fetched 2026-12): the towers' feet, bridge:support=pylon ways 1078694181 (east) and 1078694182 (west), each a
    rectangle 38.05 m across the bridge by 5.79 m along it; their centres are 344.0 m apart on a bearing of 287.3 degrees,
    which fixes the axis and the frame below. The deck's outline (man_made=bridge way 378280632) runs from 410 m west of
    mid-span to about 395 m east of it, 29.8 m wide, its middle 0.7 m north of the towers' line. The carriageways (847868257,
    847868258) and the path (554230710, on the north side). The statues: nodes 173349878 (Australia) and 2106608694 (New
    Zealand), the flag on each tower from Wikipedia.
  NSW 5 m elevation model (bare earth, m AHD): 1.9 m at both towers' feet (the shore line), 3 to 7 m under the side spans'
    ends, 19.2 and 18.3 m at the two statues on the western abutment.
  Wikipedia "Anzac Bridge": spans 345 m, 805 m long, towers 120 m, deck 32.2 m wide, two planes of stays, the stabilising
    ties, the flags, the statues (2000 and 2008). Structurae and the Roads & Infrastructure magazine's retrospective: spans
    140 + 345 + 140 m, a semi-fan of 128 stays. Structurae and others also give the towers as "69 m high", which cannot be the
    whole tower (it is close to the height of mast and legs over the deck to where the legs meet, 57 m here); 120 m is used,
    from the water to the top of the concrete.
  David Moore's construction photographs (c. 1994): the deck "30 metres above the water" at mid-span, and the published
    navigation clearance of 27 m. Mid-span is put at 31.0 m AHD (27 m clear, about 1 m of tide and the deck's depth).
  Photographs on Wikimedia Commons, matched by eye: [glebe] "Anzac Bridge viewed from Glebe October 2019" and [2021] "Anzac
    Bridge 2021" (the towers nearly end-on), [2022] "ANZAC Bridge (2022-11-04)" and [memel] "Me-Mel heading under ANZAC
    Bridge" (the eastern tower from the water), [top] "Anzac bridge top" and [pylon] "Anzac bdge pylon" (the mast from the
    deck: its panel, the anchorages, the ties), [under] "Under Anzac Bridge, Pyrmont - panoramio" (the legs below the deck,
    the cross-beam, the approach piers), [wharf] "ANZAC Bridge from Blackwattle Bay ferry wharf" (the deck's crest and the
    fans side-on), [jubilee] "Anzac Bridge from Jubilee Park" (night), [statue] "Anzac Bridge Aussie statue", [anzac1]
    "Anzac Bridge 1" (the eastern tower from the water at its foot, the deck's ribbed soffit), [wharf-park] "View from
    Blackwattle Bay Park - Sydney - Australia - 01" (the bridge from the south-west: the deck at 0.23 of the tower's height).

What is measured and what is read off photographs
  Published or mapped: the towers' places and the axis (OSM), the spans, the 120 m height, the deck's width, the stays'
    count and the mid-span deck height. The towers' width at the deck, 39.5 m over the legs here, is close to OSM's 38.05 m
    rectangle, which seems traced at deck level; the legs are kept clear of the deck's edges rather than held to it.
  Read off photographs, scaled by the height above the deck (92 m) in [2021] and [glebe], good to a metre or two: the legs'
    meeting 35 m below the top ([wharf-park] below agrees: 36 m), the mast 12.8 m across there and 8.7 m at the top, the
    legs 3.6 m across (the deck's 32.2 m passes between them: [2021] shows their inner faces at the deck's edges), the lower
    legs thickening to 6 m at their feet, which stand 12 m apart (inner faces) on the pile cap ([anzac1]), the cross-beam
    3 m deep just under the deck, the flagpole (9 m) and the plinth and figure of the statue. The deck at the towers (28 m)
    from the ratio of deck height to tower height in [2022], [jubilee] and [wharf-park] (0.23 to 0.26), which a 3.5 % grade at the towers, falling to 19.7 m at the western abutment where the ground is 19 to 20 m,
    agrees with. The deck's crest between the towers is a parabola (a vertical curve) from that grade: 3.0 m above the
    towers' deck at mid-span.
  Stays: sixteen anchorages up each edge of each face of the mast in [top], 1.8 m apart from 3 m under the top; the
    forestays reach the deck every 10 m from 20 m off the tower (the last pair from the two towers 5 m apart at mid-span,
    [wharf]), the backstays every 7.7 m from 20 m to 136 m, near the side span's end at 140 m. The deck ends of the stays
    are on its edges, 15.4 m off the axis, at the profile's height.
Simplified or guessed: the towers' sections are plain (no chamfers on the legs, the mast's along-bridge depth kept at 5.8 m,
OSM's, all the way up); the panel's tiles are not drawn; the stays' ties are two lines across each fan, at 55 and 80 % of its
reach, where [pylon] shows them, not counted; the piers are only those under the side spans' ends (twin round columns and a
crosshead, as in [under]) and one under each approach span; where the others stand is not known here, and two of the places
the approaches might have piers have buildings mapped under the deck (OSM 838895822 and 48442871), so none is drawn there.
The statues are a plinth and a figure at rest on arms reversed, both facing east (a likeness only). The edge girders and
soffit are not drawn: the bake's deck and its skirts stand for them.

Footprints: the model covers no building footprint of OpenStreetMap's. Over land the stays and ties stay under 2 m^2 of plan in
every triangle (each is a flat bar 0.25 m deep, its upright faces vertical and its other faces 0.05 m wide in plan, in lengths
of no more than 76 m), so the buildings mapped under the western side span (838451640, 838895822) keep their footprints; the
towers stand on their own pylon outlines and the piers where nothing is mapped.

Levels of detail (tools/bake/lod.py): the towers' members are each a solid of eight corners (twelve triangles), which every
level keeps as built, so the far form is still the two towers to their full 120 m; each stay is one bar, or bars over 32 m
long where the plan rule splits it, so it survives at the far level as a thin line. The ties, guide pipes, flags, pole, light
and statues drop out at the far level, and the piers too (under the bake's deck; their round columns are gathered at the
middle level). Near 8,700 triangles, middle 5,800, far 2,700.
"""
import math
import numpy as np
from geo import fwd, inv
from cities.painted import Paint, LIT

# ---- the frame: s along the axis (+ toward Pyrmont, east-south-east), t across it (+ north), z m AHD; s = 0 at mid-span
TOWER_E = (151.1875525, -33.8696183)       # centre of OSM 1078694181, the eastern tower's feet (lon, lat)
TOWER_W = (151.1840033, -33.8686938)       # centre of OSM 1078694182, the western tower's
_E, _W = (np.array([float(v) for v in fwd(*p)]) for p in (TOWER_E, TOWER_W))
MID = (_E + _W) / 2
AX = (_E - _W) / np.linalg.norm(_E - _W)  # bearing 107.3 degrees
AC = np.array([-AX[1], AX[0]])              # north-north-east, across
HALF = float(np.linalg.norm(_E - _W) / 2)  # 172.0 m: OSM's towers are 344.0 m apart for the published 345 m span

# ---- the deck: the profile this model was built to (deck top on the axis, m AHD), by s
CREST = 31.0                               # mid-span: 27 m navigation clearance, tide and depth; "30 m above the water" (Moore)
GRADE = 0.035                              # at the towers and on down the side spans and approaches, both ways
TOWER_DECK = CREST - GRADE * HALF / 2      # 28.0: the vertical curve between the towers is a parabola meeting the grade there
ENDS = (-410.0, 400.0)                     # the deck's western abutment (OSM's outline) and the eastern end of the profile
EDGE = 15.4                                # the stays meet the deck this far off the axis: inside its 16.1 m half-width
DEPTH = 2.6                                # the deck's depth under its top, for the piers' heads


def deck(s):
    """Deck height (m AHD) on the axis at s."""
    s = np.abs(np.asarray(s, 'f8'))
    return np.where(s <= HALF, CREST - GRADE / (2 * HALF) * s ** 2, TOWER_DECK - GRADE * (s - HALF))


def deck_profile(step=20.0, r=40.0):
    """The deck as DECKS entries (lat, lon, radius, height): circles every `step` metres along the axis from the western
    abutment to 400 m east of mid-span. Each lifts the deck to its full height within 0.65 r (bake.py), which holds both
    carriageways (6 m either side) and the path (12 m north)."""
    out = []
    for s in np.arange(ENDS[0], ENDS[1] + step / 2, step):
        lon, lat = inv(*(MID + AX * s)); out.append((round(float(lat), 6), round(float(lon), 6), r, round(float(deck(s)), 1)))
    return out


# ---- the towers: across measures are horizontal half-widths off the axis, along measures half-depths, heights m AHD
GROUND = 1.9                               # at both towers' feet (NSW 5 m elevation model)
TOP = 120.0                                # top of the mast's concrete: the published 120 m, from the water
JOIN = TOP - 35.0                          # where the legs meet ([2021], [glebe], [memel])
PORTAL = JOIN - 3.0                        # the flat head of the opening between the legs ([top])
MAST = (6.4, 4.35)                         # the mast's half-width across at JOIN and at TOP (12.8 and 8.7 m)
ALONG = 2.9                                # half the legs' and mast's depth along the bridge: OSM's 5.79 m
KNEE = 22.3                                # the legs' widest, at the foot of the cross-beam under the deck
LEG_KNEE = 19.3                            # a leg's centre line there; it leans in to MAST[0] - LEG_W at JOIN
LEG_W = 1.8                                # half a leg's width across (horizontal): 3.6 m
FOOT = (1.0, 9.0, 3.0, 3.5)                # the lower legs' foot in the pile cap: z, centre, half-width across, half-depth along
CAP = (-1.0, 3.0, 14.0, 6.0)               # the pile cap: bottom, top, half across, half along
BEAM = (KNEE, KNEE + 3.0, 2.0)             # the cross-beam under the deck: bottom, top, half-depth along
PANEL = (JOIN + 2.0, TOP - 1.5, 1.0, 1.6)  # the tiled panel on each face across: bottom, top, concrete margin each side, the
                                           # height of its cut corners ([top], [statue])
POLE = (9.0, 0.13, 4.2, 2.1)               # the flagpole's height above the top and half-width; the flag's fly and hoist
# ---- the stays: per plane at each tower
STAYS = 16
ANCHOR_TOP, ANCHOR_STEP = TOP - 3.0, 1.8   # the highest anchorage on the mast and the spacing down it ([top])
FORE = 20.0 + 10.0 * np.arange(STAYS)      # deck anchorages of the forestays, metres from the tower toward mid-span
BACK = np.linspace(20.0, 136.0, STAYS)     # and of the backstays, over the 140 m side span
STAY = (0.25, 0.05, 76.0)                  # a stay's depth (upright) and width (in plan), and its longest bar in plan: every
                                           # triangle stays under 2 m^2 in plan (76 x 0.05 / 2 = 1.9)
SLEEVE = (3.0, 0.42)                       # the steel guide pipe round each stay's foot: length, width
TIES = (0.55, 0.80)                        # the ties across each fan, as fractions of the fan's reach
# ---- piers: s of each, and the twin columns' offset, radius; the crosshead's half-length, depth, half-width
PIERS = (-380.0, -312.0, 312.0, 345.0)
COLUMN = (8.0, 1.7)
HEAD = (12.5, 1.8, 1.2)
PIER_GROUND = {-380.0: 4.0, -312.0: 2.8, 312.0: 4.6, 345.0: 4.6}   # lowest ground at the columns (NSW 5 m elevation model)
# ---- the statues: (lon, lat), ground (m AHD), and which flag
STATUES = [((151.1815556, -33.8678833), 19.2, 'au'), ((151.1810364, -33.8681358), 18.3, 'nz')]
PLINTH = (1.75, 1.55, 2.8)                 # radius at the foot and the top, height ([statue], railings 1.1 m for scale)
FIGURE = 2.45                              # the figure's height to the hat's crown

CONCRETE = '#aaa69e'                      # the towers in sun, warm pale grey ([2022], [statue])
CONCRETE_DARK = '#8f8b84'                 # the pile caps and piers, weathered
PANEL_C = '#d4d5d1'                       # the tiled panels ([top])
CABLE = '#a6aaac'                         # the stays' grey sheaths
STEEL = '#c3c6c7'                         # the guide pipes at their feet
POLE_C = '#e4e4e1'
NAVY, RED, WHITE = '#1b2a6e', '#c8102e', '#f3f3f1'
BEACON = '#ff3b1f'                        # the aviation light on each tower's top
BRONZE = '#4a3f33'
GRANITE = '#a6978a'


def P(s, t, z):
    """A point of the bridge's frame in the city's: x east, n north, z."""
    return np.array([*(MID + AX * s + AC * t), z])


def solid(m, lo, hi):
    """A closed solid of eight corners between two rings of four (bottom and top, same order), wound outward."""
    v = np.array(list(lo) + list(hi), 'f8'); c = v.mean(0)
    f = np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7]])
    A, B, C = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    out = np.einsum('ij,ij->i', np.cross(B - A, C - A), (A + B + C) / 3 - c) < 0
    f[out] = f[out][:, ::-1]; m.add(v, f)


def ring(s0, t, z, a, w):
    """Four corners of a horizontal rectangle at height z: centred s0 + 0 along, t across, half-depth a, half-width w."""
    return [P(s0 + i * a, t + j * w, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def box(m, s0, s1, t0, t1, z0, z1):
    solid(m, [P(s, t, z0) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))], [P(s, t, z1) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])


def bar(m, a, b, deep, wide):
    """A stay's bar from a to b: `deep` in its upright plane, `wide` across it, level; so its upright faces are vertical."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = (b - a) / np.linalg.norm(b - a)
    q = np.cross(e, [0, 0, 1.]); q /= np.linalg.norm(q); p = np.cross(q, e)
    lo = [a + p * i * deep / 2 + q * j * wide / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid(m, lo, [c + (b - a) for c in lo])


def stay(m, a, b):
    """A stay as bars no longer than STAY[2] in plan, each over 32 m long where it has to be cut (lod.py keeps such)."""
    n = max(1, math.ceil(np.hypot(*(b - a)[:2]) / STAY[2]))
    for k in range(n): bar(m, a + (b - a) * k / n, a + (b - a) * (k + 1) / n, STAY[0], STAY[1])


def leg_c(z):
    """The upper leg's centre line, across, at z: from LEG_KNEE at the knee to MAST[0] - LEG_W at JOIN."""
    return LEG_KNEE + (MAST[0] - LEG_W - LEG_KNEE) * (z - KNEE) / (JOIN - KNEE)


def mast_w(z): return MAST[0] + (MAST[1] - MAST[0]) * (z - JOIN) / (TOP - JOIN)


def tower(C, sc, flag):
    """One tower at s = sc; `flag` 'au' or 'nz'."""
    c, k = C['concrete'], C['cap']
    box(k, sc - CAP[3], sc + CAP[3], -CAP[2], CAP[2], CAP[0], CAP[1])
    for e in (-1, 1):
        z0, tc, w0, a0 = FOOT
        solid(c, ring(sc, e * tc, z0, a0, w0), ring(sc, e * LEG_KNEE, KNEE, ALONG, LEG_W))                     # lower leg
        solid(c, ring(sc, e * LEG_KNEE, KNEE, ALONG, LEG_W), ring(sc, e * leg_c(PORTAL + 1), PORTAL + 1, ALONG, LEG_W))  # upper leg
    b0, b1, ba = BEAM; bt = leg_c(b1) - LEG_W + .3
    box(c, sc - ba, sc + ba, -bt, bt, b0, b1)                                                                   # the cross-beam
    wp = leg_c(PORTAL) + LEG_W
    solid(c, ring(sc, 0, PORTAL, ALONG, wp), ring(sc, 0, JOIN, ALONG, MAST[0]))                                 # the opening's head
    solid(c, ring(sc, 0, JOIN, ALONG, MAST[0]), ring(sc, 0, TOP, ALONG, MAST[1]))                               # the mast
    # the tiled panels on the two faces across the bridge, standing 0.08 m proud; their cut corners as a tapered block
    z0, z1, mg, cut = PANEL
    for f in (-1, 1):
        d0, d1 = f * (ALONG - .1), f * (ALONG + .08)
        w = lambda z: mast_w(z) - mg
        solid(C['panel'], [P(sc + d, t, z0 + cut) for d, t in ((d0, -w(z0 + cut)), (d1, -w(z0 + cut)), (d1, w(z0 + cut)), (d0, w(z0 + cut)))],
              [P(sc + d, t, z1) for d, t in ((d0, -w(z1)), (d1, -w(z1)), (d1, w(z1)), (d0, w(z1)))])
        solid(C['panel'], [P(sc + d, t, z0) for d, t in ((d0, -w(z0) + cut), (d1, -w(z0) + cut), (d1, w(z0) - cut), (d0, w(z0) - cut))],
              [P(sc + d, t, z0 + cut) for d, t in ((d0, -w(z0 + cut)), (d1, -w(z0 + cut)), (d1, w(z0 + cut)), (d0, w(z0 + cut)))])
    # the aviation light, the flagpole and the flag, flying along the bridge
    box(C['beacon'], sc - .25, sc + .25, MAST[1] - 1.0, MAST[1] - .5, TOP, TOP + .5)
    h, r, fly, hoist = POLE
    box(C['pole'], sc - r, sc + r, -r, r, TOP, TOP + h)
    flag_on(C, sc + r, TOP + h - .2 - hoist, fly, hoist, flag)


def flag_on(C, s0, z0, fly, hoist, kind):
    """A flag in the plane of the bridge's axis, its hoist at s0, its foot at z0: field, Union Jack canton, stars."""
    th = .04
    def rect(m, a0, a1, b0, b1, d=0.0): box(m, s0 + a0, s0 + a1, -th - d, th + d, z0 + b0, z0 + b1)
    def poly(m, pts, d):
        """A flat polygon (a, b) on the flag, as a thin solid (fans of the convex outline)."""
        pts = np.asarray(pts, 'f8'); n = len(pts); ctr = pts.mean(0)
        for i in range(n):
            q = [ctr, pts[i], pts[(i + 1) % n]]
            lo = [P(s0 + a, -th - d, z0 + b) for a, b in q]; hi = [P(s0 + a, th + d, z0 + b) for a, b in q]
            v = np.array(lo + hi); f = np.array([[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]])
            A, B, Cc = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; o = np.einsum('ij,ij->i', np.cross(B - A, Cc - A), (A + B + Cc) / 3 - v.mean(0)) < 0
            f[o] = f[o][:, ::-1]; m.add(v, f)
    def star(m, a, b, r, k, d): poly(m, [(a + (r if i % 2 == 0 else .42 * r) * math.sin(math.pi * i / k), b + (r if i % 2 == 0 else .42 * r) * math.cos(math.pi * i / k)) for i in range(2 * k)], d)
    rect(C['navy'], 0, fly, 0, hoist)
    cw, ch = fly / 2, hoist / 2                                       # the canton, upper hoist quarter
    for sgn in (-1, 1):                                               # white saltire, then the red one
        poly(C['white'], [(0, hoist - .12), (.12, hoist), (cw, ch + .12), (cw - .12, ch)] if sgn > 0 else [(0, ch + .12), (.12, ch), (cw, hoist - .12), (cw - .12, hoist)], .01)
        poly(C['red'], [(0, hoist - .05), (.05, hoist), (cw, ch + .05), (cw - .05, ch)] if sgn > 0 else [(0, ch + .05), (.05, ch), (cw, hoist - .05), (cw - .05, hoist)], .02)
    rect(C['white'], 0, cw, ch + ch / 2 - .17, ch + ch / 2 + .17, .03); rect(C['white'], cw / 2 - .17, cw / 2 + .17, ch, hoist, .03)
    rect(C['red'], 0, cw, ch + ch / 2 - .1, ch + ch / 2 + .1, .04); rect(C['red'], cw / 2 - .1, cw / 2 + .1, ch, hoist, .04)
    if kind == 'au':
        star(C['white'], cw / 2, ch / 2, .3, 7, .02)                  # the Commonwealth Star under the canton
        for a, b, r in ((.75, .22, .13), (.75, .78, .13), (.6, .5, .13), (.88, .58, .13), (.82, .42, .07)):
            star(C['white'], fly * a, hoist * b, r * hoist / 1.0, 7 if r > .1 else 5, .02)
    else:
        for a, b in ((.75, .2), (.75, .72), (.64, .5), (.86, .56)):
            star(C['white'], fly * a, hoist * b, .16, 5, .015); star(C['red'], fly * a, hoist * b, .11, 5, .03)


def fans(C, sc):
    """The 64 stays of the tower at sc, their guide pipes, and the ties across each fan."""
    toward = -np.sign(sc)                                             # toward mid-span
    for e in (-1, 1):
        for f, reach in ((toward, FORE), (-toward, BACK)):
            lines = []
            for k in range(STAYS):
                z = ANCHOR_TOP - ANCHOR_STEP * (STAYS - 1 - k)            # the nearest stay leaves the lowest anchorage
                top = P(sc + f * (ALONG + .1), e * (mast_w(z) - .7), z)
                sd = sc + f * reach[k]; foot = P(sd, e * EDGE, float(deck(sd)) + .15)
                stay(C['cable'], top, foot); lines.append((top, foot))
                u = (top - foot) / np.linalg.norm(top - foot)
                bar(C['steel'], foot, foot + u * SLEEVE[0], SLEEVE[1], SLEEVE[1])
            for fr in TIES:                                           # ties: down through the stays at one distance out
                d = reach[-1] * fr; pts = []
                for top, foot in lines[::-1]:
                    a, b = (np.dot(q[:2] - P(sc, 0, 0)[:2], AX) * f for q in (top, foot))
                    if b > d > a: pts.append(top + (foot - top) * (d - a) / (b - a))
                for p0, p1 in zip(pts, pts[1:]): bar(C['tie'], p0, p1, .05, .05)


def pier(C, s):
    zt = float(deck(s)) - DEPTH; g = PIER_GROUND[s]; hl, hd, hw = HEAD; c = C['pier']
    for e in (-1, 1):
        n = 12; t0 = e * COLUMN[0]; r = COLUMN[1]
        pts = [(s + r * math.cos(2 * math.pi * i / n), t0 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        lo = np.array([P(a, b, g - 1.5) for a, b in pts]); hi = np.array([P(a, b, zt - hd) for a, b in pts])
        v = np.vstack([lo, hi, [P(s, t0, g - 1.5), P(s, t0, zt - hd)]]); i = np.arange(n); j = (i + 1) % n
        f = np.concatenate([np.column_stack([i, j, n + j]), np.column_stack([i, n + j, n + i]), np.column_stack([np.full(n, 2 * n), j, i]), np.column_stack([np.full(n, 2 * n + 1), n + i, n + j])])
        A, B, Cc = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; o = np.einsum('ij,ij->i', np.cross(B - A, Cc - A), (A + B + Cc) / 3 - v[:2 * n].mean(0)) < 0
        f[o] = f[o][:, ::-1]; c.add(v, f)
    # the crosshead, in pieces under 2 m^2 of plan per triangle (nothing is mapped under these, but they are cheap)
    edges = np.linspace(-hl, hl, 17)
    for t0, t1 in zip(edges, edges[1:]): box(c, s - hw, s + hw, t0, t1, zt - hd, zt - .05)


def statue(C, lon, lat, g, kind):
    """A tapered granite plinth with a stepped cap, and a soldier at rest on arms reversed, facing east along the bridge."""
    x, n = (float(v) for v in fwd(lon, lat)); o = np.array([x, n])
    def Q(a, b, z): return np.array([*(o + AX * a + AC * b), z])       # a along the bridge (east), b across
    r0, r1, hp = PLINTH; k = 16; ang = 2 * math.pi * np.arange(k) / k
    def drum(m, ra, rb, za, zb):
        lo = np.array([Q(ra * math.cos(t), ra * math.sin(t), za) for t in ang]); hi = np.array([Q(rb * math.cos(t), rb * math.sin(t), zb) for t in ang])
        v = np.vstack([lo, hi, [Q(0, 0, za), Q(0, 0, zb)]]); i = np.arange(k); j = (i + 1) % k
        f = np.concatenate([np.column_stack([i, j, k + j]), np.column_stack([i, k + j, k + i]), np.column_stack([np.full(k, 2 * k), j, i]), np.column_stack([np.full(k, 2 * k + 1), k + i, k + j])])
        A, B, Cc = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ou = np.einsum('ij,ij->i', np.cross(B - A, Cc - A), (A + B + Cc) / 3 - v[:2 * k].mean(0)) < 0
        f[ou] = f[ou][:, ::-1]; m.add(v, f)
    drum(C['granite'], r0, r1, g - 1.0, g + hp - .25); drum(C['granite'], r1 - .15, r1 - .3, g + hp - .25, g + hp)
    z = g + hp; drum(C['bronze'], .7, .7, z, z + .12); z += .12; s = FIGURE / 2.45; b = C['bronze']
    def blk(a0, a1, b0, b1, z0, z1):
        solid(b, [Q(a0, b0, z + z0 * s), Q(a1, b0, z + z0 * s), Q(a1, b1, z + z0 * s), Q(a0, b1, z + z0 * s)],
              [Q(a0, b0, z + z1 * s), Q(a1, b0, z + z1 * s), Q(a1, b1, z + z1 * s), Q(a0, b1, z + z1 * s)])
    for e in (-1, 1): blk(-.14 * s, .14 * s, e * .07 * s, e * .27 * s, 0, 1.2)          # legs, puttees
    blk(-.17 * s, .17 * s, -.3 * s, .3 * s, 1.15, 1.95)                                 # tunic
    for e in (-1, 1): blk(-.05 * s, .35 * s, e * .2 * s, e * .36 * s, 1.35, 1.9)        # arms, forward to the rifle's butt
    blk(-.1 * s, .12 * s, -.1 * s, .1 * s, 1.95, 2.25)                                  # head, bowed
    blk(-.34 * s, .34 * s, -.34 * s, .34 * s, 2.22, 2.27); blk(-.14 * s, .14 * s, -.15 * s, .15 * s, 2.27, 2.45)  # slouch hat: brim, crown
    blk(.32 * s, .4 * s, -.04 * s, .04 * s, 0, 1.75)                                    # the rifle, muzzle on the boot


def anzac_bridge():
    p = Paint()
    C = dict(concrete=p(CONCRETE), cap=p(CONCRETE_DARK), pier=p(CONCRETE_DARK), panel=p(PANEL_C), cable=p(CABLE), steel=p(STEEL),
             tie=p(CABLE), pole=p(POLE_C), navy=p(NAVY), red=p(RED), white=p(WHITE), beacon=p(BEACON, LIT), bronze=p(BRONZE),
             granite=p(GRANITE))
    for sc, flag in ((HALF, 'au'), (-HALF, 'nz')):
        tower(C, sc, flag); fans(C, sc)
    for s in PIERS: pier(C, s)
    for (lon, lat), g, kind in STATUES: statue(C, lon, lat, g, kind)
    return p.models('Anzac Bridge', 'Bridge')
