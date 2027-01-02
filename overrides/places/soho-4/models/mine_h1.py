from block import *


def seg(h, x0, x1, y0, y1, rise, n=4):
    """A window with a curved head, from picture pixels."""
    a, b, lo, hi = h.X(x0), h.X(x1), h.Y(y1), h.Y(y0)
    r = h.Y(y0) - h.Y(y0 + rise)
    t = np.linspace(0, np.pi, n + 1)
    return s.Polygon([(a, lo), (b, lo), *[((a + b) / 2 + (b - a) / 2 * np.cos(q), hi - r + r * np.sin(q)) for q in t]])


def green(h, x0, x1, y, d=.07, high=.25, name="green"):
    """A window box of plain plants."""
    f, a, b = h.f, h.X(x0), h.X(x1)
    f.box("iron", a, b, y, y + .12, -.02, d + .05, (0, 4))
    f.box(name, a + .03, b - .03, y + .12, y + high, d - .07, d + .06, (0, 4))
    n = max(2, int((b - a) / .42))
    for k in range(n):
        f.bump(name, a + (k + .5) * (b - a) / n, y + high + (.04 if k % 2 else -.02), .2, d, .12, 3)


def box(h, name, x0, x1, y0, y1, d0, d1, skip=()):
    """A box from picture pixels, y0 the upper edge."""
    h.f.box(name, h.X(x0), h.X(x1), h.Y(y1), h.Y(y0), d0, d1, skip)


def dots(h, pts, name="iron", r=5):
    for x, y in pts:
        box(h, name, x - r, x + r, y - r, y + r, 0, .03, (4,))


def smooth(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    self.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.014), d + .015, d + .015, "none")


Block.sign = smooth
