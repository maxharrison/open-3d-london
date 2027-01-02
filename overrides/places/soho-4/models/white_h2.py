from block import *


def stripes(h, piers, y0, y1, step=.5):
    y = h.Y(y0)
    while y + .24 < h.Y(y1):
        for a, b in piers:
            h.f.box("brick", h.X(a), h.X(b), y, y + .24, 0, .012, (0, 1, 3, 4, 5))
        y += step


def windows(h, wall, boxes):
    """Wide windows of three lights with a transom."""
    for w in boxes:
        h.win(w, wall, 3, 1, -.2, "stone", split=False)
        x0, h0, x1, h1 = w.bounds
        h.f.box("sash", x0, x1, h1 - .45, h1 - .38, -.2, -.16, (4,))
