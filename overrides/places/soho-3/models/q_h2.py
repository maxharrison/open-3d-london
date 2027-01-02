from block import *


def seg(h, x0, x1, y0, y1, rise=.18):
    """An opening with a segmental head, from picture pixels."""
    a, b, lo, hi = h.X(x0), h.X(x1), h.Y(y1), h.Y(y0)
    t = np.linspace(0, 1, 4)
    return s.Polygon([(a, lo), (b, lo), *[(b + (a - b) * q, hi - rise * (2 * q - 1) ** 2) for q in t]])


def quad(f, name, x0, x1, y0, y1, d):
    f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")


def win(h, w, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", glass="glass"):
    """A cheap window: a white back with panes of glass on it."""
    f = h.f
    x0, y0, x1, y1 = w.bounds
    if d < 0:
        f.reveal(wall, w, d, 0)
    f.relief(wood, w, d, d, "none")
    dx, dy = (x1 - x0 - .08) / cols, (y1 - y0 - .08) / rows
    for i in range(cols):
        for j in range(rows):
            a, b = x0 + .04 + i * dx, y0 + .04 + j * dy
            quad(f, glass, a + .025, a + dx - .025, b + .025, b + dy - .025, d + .012)
    if sill:
        f.box(sill, x0 - .08, x1 + .08, y0 - .1, y0, 0, .09, (0, 3, 4, 5))


def head(h, name, w, t=.24, wide=.08, key=None, d=.04, rise=.18):
    """A curved brick head over a segmental window, with an optional keystone."""
    f = h.f
    x0, _, x1, y1 = w.bounds
    q = np.linspace(0, 1, 4)
    low = [(x0 - wide + (x1 - x0 + 2 * wide) * k, y1 - rise * (2 * k - 1) ** 2) for k in q]
    f.relief(name, s.Polygon(low + [(x, y + t) for x, y in low[::-1]]), d, d, "none")
    if key:
        c = (x0 + x1) / 2
        f.box(key, c - .09, c + .09, y1 - .02, y1 + t + .08, 0, .09, (4,))


def shop(h, w, wall, frame, cols=2, transom=True, d=-.16, glass="clear"):
    f = h.f
    x0, y0, x1, y1 = w.bounds
    f.reveal(frame, w, d, 0)
    f.relief(glass, w, d, d, "none")
    f.relief(frame, w.difference(w.buffer(-.07, join_style="mitre")), d + .03, d + .03, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.box(frame, c - .03, c + .03, y0, y1, d, d + .04, (0, 1, 4))
    if transom:
        f.box(frame, x0, x1, y1 - .55, y1 - .48, d, d + .04, (3, 4, 5))


def door(h, x0, x1, ytop, frame, leaf, y0=.02, light=.45, glazed=False):
    """x0, x1, ytop in pixels. Returns the opening."""
    f = h.f
    a, b, t = h.X(x0), h.X(x1), h.Y(ytop)
    w = s.box(a, y0, b, t)
    top = t - light
    f.reveal(frame, w, -.2, 0)
    f.relief(leaf, s.box(a, y0, b, top), -.2, -.2, "none")
    if light:
        f.relief("glass", s.box(a, top, b, t), -.2, -.2, "none")
        f.box(frame, a, b, top - .04, top + .03, -.2, -.14, (3, 4, 5))
    if glazed:
        f.relief("clear", s.box(a + .12, y0 + .5, b - .12, top - .12), -.19, -.19, "none")
    else:
        for u, v in ((.2, .85), (1.05, top - y0 - .18)):
            f.relief(frame, s.box(a + .14, y0 + u, b - .14, y0 + v), -.185, -.185, "none")
    f.box("stone", b - .16, b - .11, y0 + 1.0, y0 + 1.08, -.2, -.15, (4,))
    return w


def board(h, name, x0, x1, y0, y1, d=.1):
    """A board from picture pixels. Returns its box in metres."""
    a, b = max(h.X(x0), 0), min(h.X(x1), h.W)
    lo, hi = h.Y(y1), h.Y(y0)
    h.f.box(name, a, b, lo, hi, 0, d, (4,))
    return a, b, lo, hi


def words(h, word, box, colour, tall=.3, pad=.15, d=.102):
    a, b, lo, hi = box
    mid, w = (a + b) / 2, min(b - a - 2 * pad, len(word) * tall * .75)
    h.sign(word, mid - w / 2, mid + w / 2, (lo + hi - tall) / 2, (lo + hi + tall) / 2, d, colour, .16)


def pipe(h, px, top, low=.1, name="iron"):
    c = h.X(px)
    h.f.box(name, c - .05, c + .05, low, top, 0, .1, (0, 4))


def dormer(h, c, half, h0, h1, wall, cap="stone", depth=1.2):
    """A gabled window above the parapet."""
    f = h.f
    f.box(wall, c - half, c + half, h0, h1, -depth, -.1, (0,))
    w = s.box(c - half * .55, h0 + .3, c + half * .55, h1 - .15)
    f.relief("glass", w, -.095, -.095, "none")
    f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.09, -.09, "none")
    f.box("sash", c - .025, c + .025, h0 + .3, h1 - .15, -.095, -.08, (0, 1, 4))
    f.box(cap, c - half - .1, c + half + .1, h1, h1 + .12, -depth, 0, (4,))
    f.gable(wall, c - half, c + half, h1 + .12, half * .8, -depth, -.08)
