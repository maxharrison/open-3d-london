import letters
from block import *


def seg(h, x0, x1, y0, y1, rise=.16):
    """A window with a segmental head, in pixels."""
    a, b, lo, hi = h.X(x0), h.X(x1), h.Y(y1), h.Y(y0)
    t = np.linspace(0, 1, 6)
    return s.Polygon([(a, lo), (b, lo), *[(b - (b - a) * q, hi - rise + rise * 4 * q * (1 - q)) for q in t]])


def rects(h, xs, y0, y1):
    return [h.rect(a, b, y0, y1) for a, b in xs]


def shop(h, xs, names, y=(1.3, 1.8), d=-2.35):
    h.goods(xs[0], xs[1], y, names, max(3, int((xs[1] - xs[0]) / .45)))
    h.lights(xs[0], xs[1], 2.3, -1.0, 3)


def trim(f, name, w, width, d=.02):
    """A flat frame round an opening."""
    x0, y0, x1, _ = w.bounds
    f.relief(name, w.buffer(width, join_style="mitre").difference(w).intersection(s.box(x0 - 1, y0, x1 + 1, 999)), d, d, "none")


def shop(h, xs, names, y=(1.5,), d=-2.35):
    h.goods(xs[0], xs[1], y, names, max(3, int((xs[1] - xs[0]) / .65)))
    h.lights(xs[0], xs[1], 2.3, -1.0, 2, "sash")


def lite(h, w, wall, d=-.14, wood="sash", mid=True, up=False):
    """A window with few triangles: the frame is a pane behind the glass."""
    f = h.f
    f.reveal(wall, w, d, 0)
    f.relief(wood, w, d, d, "none")
    f.relief("glass", w.buffer(-.06, join_style="mitre"), d + .01, d + .01, "none")
    x0, y0, x1, y1 = w.bounds
    if mid:
        f.relief(wood, s.box(x0, (y0 + y1) / 2 - .025, x1, (y0 + y1) / 2 + .025), d + .02, d + .02, "none")
    if up:
        f.relief(wood, s.box((x0 + x1) / 2 - .018, y0, (x0 + x1) / 2 + .018, y1 - .05), d + .02, d + .02, "none")


def flat(h, name, a, b, y0, y1, d=.02):
    """A flat panel in front of the wall, in metres."""
    h.f.relief(name, s.box(a, y0, b, y1), d, d, "none")


def word(h, text, x0, x1, h0, h1, d, name="sash"):
    """Small letters that keep their strokes."""
    h.f.relief(name, letters.text(text, x0, x1, h0, h1, .17).simplify(.012), d + .015, d + .015, "none")
