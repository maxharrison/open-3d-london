from block import *

def start(key, mats, px, H):
    base = BASE | {"in": (0xe6dcc6, 0, .85), "wood": (0x7a5434, 0, .7), "dark": (0x1b1c1f, 0, .6)}
    return Block(key, base | mats, [px], H)

def sash(h, shapes, wall, cols=2, rows=2, wood="sash", sill="stone", d=-.13):
    for w in shapes:
        h.win(w, wall, cols, rows, d, sill, wood)

def lean(h, shapes, wall, wood="sash", sill="stone"):
    """A cheap sash for long fronts."""
    f = h.f
    for w in shapes:
        x0, y0, x1, y1 = w.bounds
        f.reveal(wall, w, -.12, 0)
        f.relief("glass", w, -.12, -.12, "none")
        f.relief(wood, w.difference(w.buffer(-.07, join_style="mitre")), -.1, -.1, "none")
        f.relief(wood, s.box(x0 + .05, (y0 + y1) / 2 - .03, x1 - .05, (y0 + y1) / 2 + .03), -.1, -.1, "none")
        f.box(sill, x0 - .06, x1 + .06, y0 - .1, y0, -.05, .08, (0, 3, 4, 5))

def board(h, name, x0, x1, h0, h1, word, ink="sash", d=.1, high=.3):
    h.f.box(name, x0, x1, h0, h1, 0, d)
    if word:
        c = (h0 + h1) / 2
        h.sign(word, x0 + .15, x1 - .15, c - high / 2, c + high / 2, d, ink)

def room(h, x0, x1, n=5, shelves=(1.3, 1.9), tables=0, lamps=2):
    h.goods(x0, x1, shelves, ("wood", "sash", "stone"), n)
    for k in range(tables):
        h.table(x0 + (k + .5) * (x1 - x0) / tables, -1.0)
    h.lights(x0, x1, 2.5, -.9, lamps, "sash")
