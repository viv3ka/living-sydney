"""Decode a LERC1 ("CntZImage") blob, the format Esri's elevation tile caches serve, into a float32 array with NaN for no data.

A port of the Lerc1 part of Esri's LercDecode.js (Apache 2.0, https://github.com/Esri/lerc), vectorised with numpy. One band;
the mask is run-length coded bits, most significant first; the pixels come in blocks, each empty, constant, raw float32 or
bit-stuffed integers scaled by twice the encoder's largest error.
"""
import struct
import numpy as np


def decode(buf):
    b = memoryview(buf); fp = 0
    if bytes(b[:10]) != b'CntZImage ': raise ValueError('not a LERC1 blob')
    fp = 10
    _ver, _typ, h, w, max_err = struct.unpack_from('<iiIId', b, fp); fp += 24
    # the mask of valid pixels
    _mby, _mbx, mbytes, mmax = struct.unpack_from('<IIIf', b, fp); fp += 16
    nbits = w * h
    if mbytes > 0:
        out = bytearray(); ip = fp
        cnt = struct.unpack_from('<h', b, ip)[0]; ip += 2
        while cnt != -32768:
            if cnt > 0: out += b[ip:ip + cnt]; ip += cnt
            else: out += bytes([b[ip]]) * -cnt; ip += 1
            cnt = struct.unpack_from('<h', b, ip)[0]; ip += 2
        valid = np.unpackbits(np.frombuffer(bytes(out), 'u1'))[:nbits].astype(bool)
        if len(valid) < nbits: raise ValueError('mask too short')
        fp += mbytes
    elif mmax == 0 and _mby == 0: valid = np.zeros(nbits, bool)   # every pixel is no data
    else: valid = np.ones(nbits, bool)
    valid = valid.reshape(h, w)
    # the pixels, block by block
    nby, nbx, _pbytes, pmax = struct.unpack_from('<IIIf', b, fp); fp += 16
    out = np.full((h, w), np.nan, 'f4')
    bw, bh = w // nbx, h // nby; ax, ay = nbx + (w % nbx > 0), nby + (h % nby > 0); scale = 2 * max_err
    for by in range(ay):
        r0 = by * bh; r1 = min(h, r0 + bh)
        for bx in range(ax):
            c0 = bx * bw; c1 = min(w, c0 + bw)
            head = b[fp]; fp += 1; enc = head & 63
            if enc > 3: raise ValueError(f'bad block encoding {enc}')
            m = valid[r0:r1, c0:c1]; n = int(m.sum())
            if enc == 2:            # every valid pixel is 0
                out[r0:r1, c0:c1][m] = 0; continue
            kind = head >> 6
            if kind == 2: off = struct.unpack_from('<b', b, fp)[0]; fp += 1
            elif kind == 1: off = struct.unpack_from('<h', b, fp)[0]; fp += 2
            elif kind == 0: off = struct.unpack_from('<f', b, fp)[0]; fp += 4
            else: raise ValueError('bad block offset type')
            if enc == 3:            # every valid pixel is the offset
                out[r0:r1, c0:c1][m] = off; continue
            if enc == 0:            # raw float32, one for each valid pixel
                out[r0:r1, c0:c1][m] = np.frombuffer(bytes(b[fp:fp + 4 * n]), '<f4'); fp += 4 * n; continue
            h2 = b[fp]; fp += 1; bpp = h2 & 63; kind = h2 >> 6
            if kind == 2: nv = b[fp]; fp += 1
            elif kind == 1: nv = struct.unpack_from('<H', b, fp)[0]; fp += 2
            elif kind == 0: nv = struct.unpack_from('<I', b, fp)[0]; fp += 4
            else: raise ValueError('bad valid pixel count type')
            nb = (nv * bpp + 7) // 8; nw = (nb + 3) // 4
            raw = bytes(b[fp:fp + nb]) + b'\0' * (nw * 4 - nb); fp += nb
            words = np.frombuffer(raw, '<u4').copy()
            if nw: words[-1] = (int(words[-1]) << (8 * (nw * 4 - nb))) & 0xFFFFFFFF   # the tail word holds only its high bytes
            bits = np.unpackbits(words.astype('>u4').view('u1'))[:nv * bpp].reshape(nv, bpp) if bpp else np.zeros((nv, 0), 'u1')
            q = bits.astype('u4') @ (1 << np.arange(bpp - 1, -1, -1, dtype='u4')) if bpp else np.zeros(nv, 'u4')
            nmax = np.ceil((pmax - off) / scale) if scale else 0
            v = np.where(q < nmax, off + q * scale, pmax).astype('f4')
            if nv != n: raise ValueError(f'block has {nv} values for {n} valid pixels')
            out[r0:r1, c0:c1][m] = v
    return out
