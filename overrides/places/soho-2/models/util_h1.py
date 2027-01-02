from block import *


def shutter(h, shape, name="iron:shut", rib="iron", step=.22):
    f = h.f
    x0, y0, x1, y1 = shape.bounds
    f.relief(name, shape, -.12, -.12, "none")
    for k in range(1, int((y1 - y0) / step)):
        f.box(rib, x0, x1, y0 + k * step, y0 + k * step + .025, -.12, -.1, (0, 1, 3, 4, 5))


def arched(h, x0, x1, top, spring, bottom):
    """A shape with a curved head, from pixels."""
    a, b, ys, yt, y0 = h.X(x0), h.X(x1), h.Y(spring), h.Y(top), h.Y(bottom)
    c, r = (a + b) / 2, (b - a) / 2
    pts = [(c + r * np.cos(t), ys + (yt - ys) * np.sin(t)) for t in np.linspace(0, np.pi, 7)]
    return s.Polygon([(a, y0), (b, y0), *pts])


Block.sign = House.sign


def flatarch(h, w, name, n=7, tall=.28):
    """A flat brick arch drawn as its separate bricks."""
    x0, _, x1, y1 = w.bounds
    step = (x1 - x0 + .16) / n
    for k in range(n):
        a = x0 - .08 + k * step
        lean = (k - (n - 1) / 2) * .025
        h.f.relief(name, s.Polygon([(a + .015, y1), (a + step - .015, y1), (a + step - .015 + lean, y1 + tall), (a + .015 + lean, y1 + tall)]), .012, .012, "none")
