"""The Chinese Nationalist Party's building, 109 Little Bourke Street, before today: each state by the function that draws today's (melbourne_little_bourke.py), so what has stood throughout is the same.

  about 1903  A brick warehouse by Nahum Barnet (the heritage register, as a search quotes it). GUESS: its front. The register says Griffin's cement covers brick walls and piers;
              the twin next door, in the photograph of about 1922, has round arches, and so has this.
  1921        Walter Burley Griffin's front for the Chinese Nationalist Party. From "Chinese Nationalist Club Melbourne Chinatown" on Wikimedia Commons, a photograph of about 1922, square to it:
              the pierced screens over the windows, each of five hanging crystals, with a chain of nine more between them; four finials, two with flagstaffs; two lanterns of coloured glass.
              The lanterns' colours are read from what such film does, which turns blue pale and red and yellow dark: on one pane a white sun on blue at the mast and the rest red, the party's
              flag; on the next five bars, dark, dark, pale, pale, dark, which are the red, yellow, blue, white and black of the republic's. LIKELY. The cement's own colour is a GUESS, and so is
              that the lanterns have four panes, of which two show. The plaque's five characters are in the hand of the building's later board: in the photograph they are too small to trace.
  late 1970s  The screens were taken down (the register). The lanterns and finials go in the same year here, which is a GUESS. Today's windows, paint and board are of various later dates.
"""
import os
import numpy as np
from PIL import Image
from cities.melbourne_little_bourke import KMT, _at, kuo_min_tang
from pictures import Canvas, Place

PLACES = [Place('kuo min tang plaque', _at(KMT[0] + .25, KMT[1]), 23.45, .02)]          # u is to the west here, so the plaque's middle, u -.25, is .25 m east


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_little_bourke.png')))[2278:2809, :4536] == 4; on = im.any(0); on[:200] = False; x = np.nonzero(on)[0]; cut = np.nonzero(np.diff(x) > 40)[0]; a = np.r_[x[0], x[cut + 1]]; b = np.r_[x[cut], x[-1]] + 1
    c = Canvas(.38, .88, 220, '#a1978a', 0); q = [(u, v) for u, v in zip(a, b) if v - u > 150][:5]
    for i, (u, v) in enumerate(q):
        m = im[:, u:v]; y = np.nonzero(m.any(1))[0]; m = m[y[0]:y[-1] + 1]; c.labels((m * 1).astype('u1'), -.075, .86 - .172 * i, max(m.shape) / .15, {1: '#c3b9a6'}, {1: 1})
    return {'kuo min tang plaque': c}


PAST = [(1903, 1921, lambda: kuo_min_tang('warehouse'), 'a brick warehouse'), (1921, 1978, lambda: kuo_min_tang('griffin'), "Griffin's front, whole")]
