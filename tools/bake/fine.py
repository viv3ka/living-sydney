"""Finer points for hand-built models (bake.py's BMesh; web/src/engine/buildings.ts reads them back).

A tile keeps a point as x, height and z in sixteenths of a metre, with its height above its building's base in eighths beside them. A
painted piece (cities/painted.py) needs that last only roughly, for how far a floodlight reaches, so it is kept to a metre there
and its other six bits say how far the true point lies from its sixteenth: two bits each for x, height and z, in sixty-fourths.
A glazing bar, a stair or an arch then keeps its shape on a building that is turned from the compass. The first three numbers are
what they would be without this, so whatever reads only those is none the wiser. meta.json's `fine` says a city was baked so.
"""
import numpy as np

Q, FINE = 16., 4          # steps to a metre, and what a painted piece's are cut into


def pack(xyz, above):
    """(n, 4) int16 for points (x, height, z) from their tile's middle, each `above` its building's base, all in metres."""
    f = np.round(np.asarray(xyz, 'f8') * Q * FINE).astype('i8'); q = (f + FINE // 2) // FINE; sub = f - q * FINE + FINE // 2          # 0 to 3
    h = np.clip(np.round(above), -512, 511).astype('i8'); return np.column_stack([np.clip(q, -32767, 32767), h * 64 + sub[:, 0] + 4 * sub[:, 1] + 16 * sub[:, 2]]).astype('i2')


def unpack(p):
    """pack's points and heights again, as the shader works them out."""
    p = np.asarray(p, 'i8'); h = p[:, 3] // 64; r = p[:, 3] - h * 64; return p[:, :3] / Q + (np.column_stack([r % 4, r // 4 % 4, r // 16]) - FINE // 2) / (Q * FINE), h
