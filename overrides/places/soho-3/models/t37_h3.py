"""The two houses of one design, 37 and 38."""
from util_h3 import *


def upper(h, B, head, H, cols, Yp):
    """cols: centres of the two windows in picture pixels. Yp: pixel rows (first, second, third floor, each top and sill)."""
    f, X, Y, W = h.f, h.X, h.Y, h.W
    (a0, b0), (a1, b1), (a2, b2) = Yp
    low = [s.box(X(c) - .45, Y(b0), X(c) + .45, Y(a0)) for c in cols]
    mid = [arched(X(c) - .41, X(c) + .41, Y(b1), Y(a1), .3) for c in cols]
    top = [arched(X(c) - .41, X(c) + .41, Y(b2), Y(a2), .41) for c in cols]
    h.face(B, head, H, low + mid + top)
    S = "stucco"
    for w in low + mid + top:
        x0, y0, x1, y1 = w.bounds
        h.win(w, S, 2, 2, -.14, None, "sash", w in low) if False else h.win(w, S, 2, 2, -.14, None)
        c = (x0 + x1) / 2
        if w in low:
            f.relief(S, s.box(x0 - .17, y0 - .02, x1 + .17, y1 + .2).difference(w), .035, .035, "none")
            f.box(S, x0 - .24, x1 + .24, y1 + .45, y1 + .58, 0, .2)
            f.box(S, x0 - .36, x1 + .36, y1 + .58, y1 + .72, 0, .36)
            for e in (x0 - .16, x1 + .16):
                f.box(S, e - .07, e + .07, y1 - .05, y1 + .45, 0, .14, (4,))
        else:
            r = .3 if w in mid else .41
            ring = arched(x0 - .17, x1 + .17, y0, y1 + .17, r + .09).difference(w.buffer(.003))
            f.relief(S, ring, .045, .045, "none")
            f.relief(S, ring, 0, .045, "holes", False) if False else None
            f.box(S, c - .1, c + .1, y1 + .04, y1 + .42, .045, .12, (4,))
            f.box(S, x0 - .24, x1 + .24, y0 - .14, y0, 0, .14, (4,))
            f.box(S, x0 - .17, x1 + .17, y0 - .34, y0 - .14, 0, .05, (4,))
    # The great cornice on its brackets.
    f.box(S, 0, W, H - 1.05, H - .9, 0, .1)
    f.row(S, 0, W, .55, .16, H - .7, H - .25, 0, .42)
    f.box(S, 0, W, H - .25, H - .1, 0, .55)
    f.box(S, 0, W, H - .1, H + .05, 0, .65)
    f.box(S, 0, W, H - .7, H - .25, 0, .03, (4,))


def corbels(h, y):
    for c in (.12, h.W - .12):
        h.f.box("stucco", c - .11, c + .11, y - .45, y + .15, 0, .2)
        h.f.bump("stucco", c, y - .1, .14, .2, .06, 5 if h.key == "38" else 4)
