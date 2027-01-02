"""Finer points for hand-built models (bake.py's BMesh; web/src/engine/buildings.ts reads them back).

A tile keeps a point as x, height and z in sixteenths of a metre, with its height above its building's base in eighths beside them. A
painted piece (cities/painted.py) needs that last only roughly, for how far a floodlight reaches, so it is kept to a metre there
and its other six bits say how far the true point lies from its sixteenth: two bits each for x, height and z, in sixty-fourths.
A glazing bar, a stair or an arch then keeps its shape on a building that is turned from the compass. The first three numbers are
what they would be without this, so whatever reads only those is none the wiser. meta.json's `fine` says a city was baked so.

A rounded thing, such as a face, is painted SMOOTH and is lit as the surface its triangles stand for, not triangle by triangle. Each of its
points then needs the way that surface looks: `facing` works it out from the triangles, which meet smoothly unless they meet at an edge sharper
than CREASE, and `pack_round` puts it, 7 bits for each of two numbers, where there is room: the colour is kept to 5 bits a part (of its square
root, as the eye sees steps) and the height above the base to 5, and the 14 bits so freed hold it. `lay` packs any painted piece.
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


SMOOTH, CREASE = 42, 72.          # the paint (cities/painted.py), and the angle in degrees past which two triangles keep an edge between them


def facing(v, f, crease=CREASE):
    """(points, triangles, unit normals): the same surface, its points parted where it has an edge, each with the mean facing of the triangles that
    meet smoothly there, by the angle each has at it."""
    v = np.asarray(v, 'f8'); f = np.asarray(f, 'i8').reshape(-1, 3); _, w = np.unique(np.round(v, 4), axis=0, return_inverse=True); w = w.reshape(-1)[f]
    T = v[f]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(n, axis=1); n = n / np.maximum(area, 1e-12)[:, None]; up = np.arange(3 * len(f)); cos = np.cos(np.radians(crease))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    by = {}                                                                # corners are joined across each edge two triangles share and meet smoothly at
    for t in range(len(f)):
        for k in range(3):
            a, b = w[t, k], w[t, (k + 1) % 3]; by.setdefault((a, b) if a < b else (b, a), []).append((t, k))
    for (a, b), on in by.items():
        for i, (t, k) in enumerate(on):
            for s, j in on[i + 1:]:
                if area[t] > 1e-9 and area[s] > 1e-9 and n[t] @ n[s] < cos: continue
                for p in (a, b):
                    x = t * 3 + int(np.flatnonzero(w[t] == p)[0]); y = s * 3 + int(np.flatnonzero(w[s] == p)[0]); up[root(x)] = root(y)
    r = np.array([root(i) for i in range(3 * len(f))]); _, first, at = np.unique(r, return_index=True, return_inverse=True); e = np.roll(T, -1, 1) - T, np.roll(T, 1, 1) - T
    l = np.maximum(np.linalg.norm(e[0], axis=2) * np.linalg.norm(e[1], axis=2), 1e-12); ang = np.arccos(np.clip((e[0] * e[1]).sum(2) / l, -1, 1)).reshape(-1)
    N = np.zeros((len(first), 3)); np.add.at(N, at.reshape(-1), np.repeat(n, 3, 0) * ang[:, None]); L = np.linalg.norm(N, axis=1); N = np.where(L[:, None] > 1e-9, N / np.maximum(L, 1e-12)[:, None], n[first // 3])
    return T.reshape(-1, 3)[first], at.reshape(-1, 3), N


def pack_round(xyz, above, rgb, normal):
    """(points as `pack` gives them, colour bytes with the tint) for a rounded thing; normal is in the tile's axes: x, up, z."""
    p = pack(xyz, np.zeros(len(xyz))); n = np.asarray(normal, 'f8'); n = n / np.abs(n).sum(1, keepdims=True); e = n[:, [0, 2]].copy(); low = n[:, 1] < 0
    e[low] = (1 - np.abs(n[low][:, [2, 0]])) * np.where(n[low][:, [0, 2]] < 0, -1, 1); q = np.round((e + 1) * 63).astype('i8'); k = q[:, 0] * 128 + q[:, 1]
    h = np.clip(np.round(above), 0, 31).astype('i8') * 32 + k % 32 - 512; p[:, 3] = (h * 64 + (p[:, 3].astype('i8') % 64)).astype('i2')
    c = np.round(np.sqrt(np.asarray(rgb, 'f8') / 255) * 31).astype('i8'); b = (c[0] * 1024 + c[1] * 32 + c[2]) * 512 + k // 32
    return p, np.column_stack([b >> 16, b >> 8 & 255, b & 255, np.full(len(b), SMOOTH)]).astype('u1')


def unpack_round(p, a):
    """pack_round's points, heights, colour and normals again, as the shader works them out."""
    xyz, h = unpack(p); a = np.asarray(a, 'i8'); b = a[:, 0] * 65536 + a[:, 1] * 256 + a[:, 2]; h = h + 512; k = b % 512 * 32 + h % 32; e = np.column_stack([k // 128, k % 128]) / 63. - 1
    n = np.column_stack([e[:, 0], 1 - np.abs(e).sum(1), e[:, 1]]); low = n[:, 1] < 0; n[low] = np.column_stack([(1 - np.abs(n[low][:, 2])) * np.where(n[low][:, 0] < 0, -1, 1), n[low][:, 1], (1 - np.abs(n[low][:, 0])) * np.where(n[low][:, 2] < 0, -1, 1)])
    q = b // 512; return xyz, h // 32, np.round((np.column_stack([q // 1024, q // 32 % 32, q % 32]) / 31.) ** 2 * 255), n / np.linalg.norm(n, axis=1, keepdims=True)


def lay(v, f, paint, ox, on, base):
    """A painted piece ready for a tile whose middle is (ox, on): points, bytes and triangles. paint is (tint, red, green, blue)."""
    v = np.asarray(v, 'f8'); f = np.asarray(f, 'i8').reshape(-1, 3); tint, *c = paint; n = None
    if tint == SMOOTH and len(f): v, f, n = facing(v, f)
    xyz = np.column_stack([v[:, 0] - ox, v[:, 2], -(v[:, 1] - on)]); above = v[:, 2] - base
    if n is not None: p, a = pack_round(xyz, above, c, n[:, [0, 2, 1]] * [1, 1, -1])
    else: p, a = pack(xyz, above), np.tile(np.array([*c, tint], 'u1'), (len(v), 1))
    return p, a, f
