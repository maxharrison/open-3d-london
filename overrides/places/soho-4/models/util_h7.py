from block import *


def plants(h, x0, x1, y, d=.06, pot="sash:dark", n=None):
    """A planter with plain green lumps."""
    f = h.f
    f.box(pot, x0, x1, y, y + .18, d - .08, d + .08, (4,))
    n = n or max(2, int((x1 - x0) / .45))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.bump("green", c, y + .26 + .05 * (k % 2), .24, d, .14, 4)


def sill(h, w, name="stone"):
    x0, y0, x1, _ = w.bounds
    h.f.box(name, x0 - .07, x1 + .07, y0 - .1, y0, 0, .08, (4,))


def bulbs(h, x0, x1, y, d, n):
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        h.f.box("lamp", c - .05, c + .05, y - .05, y + .05, d, d + .05, (0, 1, 3, 4, 5))


def room(h, x0, x1, wall="wood"):
    h.counter(x0 + (x1 - x0) * .55, x1 - .15, "stone", wall)
    h.goods(x0 + .15, x1 - .15, (1.5, 1.95), ("sash", "red", "green", "wood"), max(5, int((x1 - x0) * 1.6)))
    h.lights(x0, x1, 2.35, -.8, 3)
