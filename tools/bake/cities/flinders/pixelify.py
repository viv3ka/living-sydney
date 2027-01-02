"""LIVING MELBOURNE in Pixelify Sans, the lettering LIVING SYDNEY has on Sydney Tower (cities/sydney_sydney_tower.py), for a flat sign.

Pixelify Sans (Stefie Justprince; SIL Open Font License, Google Fonts), regular: each capital on its grid of pixels, seven high, read off the font as a browser
draws it, top row first. The letters the two signs share are the same there.
"""
PIXELIFY = dict(L=('#....', '#....', '#....', '#....', '#....', '#...#', '.###.'), I=('###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'),
                V=('#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'), N=('#...#', '##..#', '#.#.#', '#.#.#', '#.#.#', '#..##', '#...#'),
                G=('.###.', '#...#', '#...#', '#.#..', '#..##', '#...#', '.###.'), E=('.###.', '#...#', '#....', '###..', '#....', '#...#', '.###.'),
                M=('.#...#.', '#.#.#.#', '#.#.#.#', '#..#..#', '#..#..#', '#..#..#', '#.....#'), B=('.###.', '#...#', '#...#', '#.##.', '#...#', '#...#', '.###.'),
                O=('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'), U=('#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
                R=('.###.', '#...#', '#...#', '#...#', '####.', '#.##.', '#..##'))
ADVANCE = {'I': 4.43, 'M': 8.39, ' ': 2.19}             # how far each letter moves the next along, in pixels; 6.42 for the rest
LIGHT = '#fff1cf'                                       # the tower's warm white


def length(text): return sum(ADVANCE.get(ch, 6.42) for ch in text) - 1.42


def pixels(W, m, text, c, w, px, front, back):
    """The line centred on u = c and w = w, a pixel px square. Each letter is laid as bars, upright runs of two pixels or more first and then the runs
    across that are left, each its own box."""
    u = c - length(text) * px / 2; top = w + 3.5 * px
    for ch in text:
        if ch != ' ':
            g = [list(r) for r in PIXELIFY[ch]]; nx = len(g[0])
            for i in range(nx):
                j = 0
                while j < 7:
                    k = j
                    while k < 7 and g[k][i] == '#': k += 1
                    if k - j >= 2:
                        W.box(m, u + i * px, u + (i + 1) * px, top - k * px, top - j * px, back, front)
                        for q in range(j, k): g[q][i] = '.'
                    j = max(k, j + 1)
            for j in range(7):
                i = 0
                while i < nx:
                    k = i
                    while k < nx and g[j][k] == '#': k += 1
                    if k > i: W.box(m, u + i * px, u + k * px, top - (j + 1) * px, top - j * px, back, front)
                    i = max(k, i + 1)
        u += ADVANCE.get(ch, 6.42) * px
