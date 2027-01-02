"""Heights are in metres, places across in pixels of the picture."""
from block import *


def start(key, mats, views, H):
    return Block(key, BASE | mats, [(a, b, 0, -1) for a, b in views], H)


def W_(h, a, b, y0, y1):
    return s.box(h.X(a), y0, h.X(b), y1)


def flat(h, w, cols=2, rows=2, glass="glass", wood="sash", d=.008):
    """A window laid on the wall, for long fronts."""
    f = h.f
    x0, a, x1, b = w.bounds
    f.relief(glass, w, d, d, "none")
    f.relief(wood, w.difference(w.buffer(-.07, join_style="mitre")), d + .012, d + .012, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - .025, a + .07, c + .025, b - .07), d + .014, d + .014, "none")
    for k in range(1, rows):
        c = a + (b - a) * k / rows
        f.relief(wood, s.box(x0 + .07, c - .025, x1 - .07, c + .025), d + .016, d + .016, "none")
