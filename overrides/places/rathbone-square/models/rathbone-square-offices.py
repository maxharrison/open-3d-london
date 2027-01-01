"""The offices of Rathbone Square, on the south side and the east side of the garden.

OSM gives the plan and the survey the lines of the walls and the heights. A photo from the garden, measured with the survey, gives the two
fronts in its corner. The fronts on both streets and the back follow them and are guessed. square.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from square import BRICK, BRONZE, DARK, FOOT, GLASS, ROOF, Square

LEDGE, TOP = 46.6, 55.3
ROWS = (31.3, 33.3), (35.1, 37.1), (39.0, 40.9), (42.7, 44.9)
UPPER = (46.8, 48.5), (50.4, 52.3)
BASE = [(62.8, -1.4), (90.8, -1.4), (91.0, 26.3), (86.9, 26.5), (86.4, 97.9), (31.3, 94.1), (31.6, 66.9), (31.6, 51.7), (54.0, 51.7), (54.0, 34.0),
        (55.0, 34.0), (55.0, 26.2), (62.8, 26.2)]
HIGH = [(70.0, 5.2), (89.0, 5.2), (89.0, 25.0), (85.4, 26.5), (84.9, 94.4), (31.4, 90.7), (31.6, 66.9), (31.6, 51.7), (54.0, 51.7), (54.0, 34.0), (64.0, 34.0),
        (64.0, 26.2), (70.0, 26.2)]
# The front that the photo shows, as shares of 17.5 m: where each group of windows starts and ends, and which of its rows it holds.
GROUPS = (.10, .19, 0, 4), (.265, .70, 2, 4), (.27, .355, 0, 2), (.43, .70, 0, 2), (.775, 1.03, 0, 4)
LIGHTS = (.095, .175), (.26, .67), (.77, 1.01)


def front(m, a, b, inside, rows=ROWS, shops=True):
    """A brick front with groups of windows of different sizes."""
    w = m.front(a, b, inside)
    n = max(1, round(w.length / 20))
    long = w.length / n
    for k in range(n):
        for p, q, low, high in GROUPS:
            x0, x1 = (k + p) * long, (k + q) * long
            x1 = min(x1, w.length - .5)
            if m.near:
                m.group(w, x0, x1, rows[low:high])
            elif (low, high) != (0, 2):
                m.group(w, x0, x1, rows if high - low == 4 or p > .4 else rows, False)
        if shops:
            for p, q in ((.09, .20), (.26, .70), (.77, .97)):
                m.group(w, (k + p) * long, (k + q) * long, ((26.95, 29.9),), False)


def small(m, a, b, inside, rows=ROWS):
    """A short front with evenly spaced windows."""
    w = m.front(a, b, inside)
    n = max(1, round(w.length / 4.2))
    for k in range(n):
        c = (k + .5) * w.length / n
        m.group(w, c - 1.1, c + 1.1, rows)
        m.group(w, c - 1.2, c + 1.2, ((26.95, 29.9),), False)


def crown(m, a, b, inside, seed):
    """The metal storeys on top."""
    w = m.front(a, b, inside)
    n = max(1, round(w.length / 20))
    long = w.length / n
    for k in range(n):
        for p, q in LIGHTS:
            m.group(w, (k + p) * long, min((k + q) * long, w.length - .4), UPPER, False)


HERE, POINT = Path(__file__).parent, (529569, 181416)
for near, end in ((True, ""), (False, "-far")):
    m = Square(near, 26.56)
    m.mass(BRICK, BASE, FOOT, LEDGE)
    m.mass(BRICK, (62.8, 5.2, 70.0, 26.2), LEDGE - .1, 51.4)
    m.mass(BRONZE, HIGH, LEDGE - .05, TOP)
    m.mass(BRONZE, (75.5, 26.8, 84.8, 33.2), TOP - .1, 60.6)
    m.mass(ROOF, (57.0, 60.0, 78.0, 84.0), TOP - .1, 56.6)
    front(m, (31.6, 51.7), (54.0, 51.7), (40, 60))
    small(m, (54.0, 51.7), (54.0, 34.0), (60, 40))
    small(m, (55.0, 34.0), (55.0, 26.2), (60, 30))
    front(m, (62.8, 26.2), (62.8, -1.4), (70, 10))
    front(m, (62.8, -1.4), (90.8, -1.4), (70, 10))
    front(m, (86.4, 97.9), (31.3, 94.1), (60, 70))
    small(m, (31.6, 66.9), (31.6, 51.7), (40, 60))
    small(m, (55.0, 26.2), (62.8, 26.2), (58, 30))
    w = m.front((62.8, 26.2), (62.8, 5.2), (68, 10))
    m.group(w, 2.0, 5.0, ((47.3, 49.8),))
    m.group(w, 7.0, 13.5, ((47.3, 49.8),))
    m.group(w, 15.5, 17.0, ((47.3, 49.8),))
    crown(m, (31.6, 51.7), (54.0, 51.7), (40, 60), 1)
    crown(m, (54.0, 51.7), (54.0, 34.0), (60, 40), 2)
    crown(m, (54.0, 34.0), (64.0, 34.0), (60, 40), 3)
    crown(m, (70.0, 5.2), (89.0, 5.2), (75, 10), 4)
    crown(m, (84.9, 94.4), (31.4, 90.7), (60, 70), 5)
    crown(m, (31.6, 66.9), (31.6, 51.7), (40, 60), 6)
    crown(m, (89.0, 5.2), (89.0, 25.0), (75, 10), 7)
    if near:                                 # the dark awning over the restaurant in the corner of the garden
        w = m.front((31.6, 51.7), (54.0, 51.7), (40, 60))
        w.sweep(DARK, [(0, 29.75), (1.7, 28.9), (1.7, 29.0), (0, 29.9)], 6.0, 14.0)
    m.finish(HERE / f"rathbone-square-offices{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
