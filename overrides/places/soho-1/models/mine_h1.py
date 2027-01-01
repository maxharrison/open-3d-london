"""Shared by my houses: the board with a name, and what stands in a shop."""
from block import *

IN = "stucco:in"
MATS = BASE | {IN: (0xd9c9a8, 0, .85), "wood": (0x6e4a30, 0, .7), "lamp": (0xffc060, 0, .4)}


_full = Front.box


def _thin(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Small trim keeps only its front and the one face that a person in the street sees."""
    if d0 >= -.05 and d1 - d0 <= .16 and h1 - h0 <= .2 and (not skip or skip == (4,) or skip == (0, 4)):
        skip = (4, 3, 5, 1 if h0 > 2 else 0)
    _full(f, name, s0, s1, h0, h1, d0, d1, skip)


Front.box = _thin


def _win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """face() already draws the sides of the opening."""
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.relief(glass, shape, d, d, "none")
    f.relief(wood, shape.difference(shape.buffer(-.06, join_style="mitre")), d, d + .03, "none")
    bars = [s.box(x0 + (x1 - x0) * k / cols - .015, h0 + .05, x0 + (x1 - x0) * k / cols + .015, h1 - .05) for k in range(1, cols)]
    bars += [s.box(x0 + .05, h0 + (h1 - h0) * k / rows - .018, x1 - .05, h0 + (h1 - h0) * k / rows + .018) for k in range(1, rows)]
    for b in bars:
        f.relief(wood, b.intersection(shape), d, d + .025, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


Block.win = _win


def _sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(min(.03, max(.012, (h1 - h0) * .055))), d + .015, d + .015, "none")


Block.sign = _sign


def _goods(h, x0, x1, shelves, names, n=8, d=-2.35, size=.2):
    """Flat shelves and goods against the back wall."""
    f = h.f
    for k, y in enumerate(shelves):
        f.relief("wood", s.box(x0, y - .06, x1, y), d, d, "none")
        for i in range(n):
            c = x0 + (i + .5) * (x1 - x0) / n
            tall = .18 + .06 * ((i * 7 + k * 3) % 5)
            f.relief(names[(i + k) % len(names)], s.box(c - .11, y, c + .11, y + tall), d + .02, d + .02, "none")


Block.goods = _goods


def board(h, word, x0, x1, y0, y1, ground, ink="sash", d=.08, size=None, thick=.16):
    h.f.box(ground, x0, x1, y0, y1, 0, d, (4,))
    m = (y0 + y1) / 2
    s_ = size or (y1 - y0) * .65
    h.sign(word, x0 + .15, x1 - .15, m - s_ / 2, m + s_ / 2, d + .005, ink, thick)


def inside(h, x0, x1, tables=2, shelf=True, counter=False):
    if shelf:
        h.goods(x0, x1, (1.2, 1.75), ("sash", "wood", "lamp"), max(3, int((x1 - x0) / .45)))
    if counter:
        h.counter(x0 + .2, x1 - .2, "stone", "wood")
    tables = min(tables, 1)
    for k in range(tables):
        h.cafe(x0 + (k + .5) * (x1 - x0) / tables, -.9)


def view(h, i=0):
    h.use(i)
    return h.f, h.X, h.Y, h.W
