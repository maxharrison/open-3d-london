from block import *


def _sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    self.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.012), d + .015, d + .015, "none")


Block.sign = _sign


def start(key, mats, px, H=None):
    return Block(key, BASE | {"in": (0xe8dcc2, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xf4d690, 0, .5)} | mats, [px], H)


def base(h, wall, head, holes, floor="wood"):
    h.body(wall, head, floor=floor)
    h.face(wall, head, h.H, holes)
    h.parapet(wall, h.H)


def ground(h, frame, head, shops=(), doors=(), inside=True):
    """shops: (x0, x1, sill m, top m, columns). doors: (x0, x1, top m, leaf, glazed). x in picture pixels."""
    w = [s.box(h.X(a), lo, h.X(b), hi) for a, b, lo, hi, n in shops]
    d = [s.box(h.X(a), .05, h.X(b), t) for a, b, t, leaf, g in doors]
    h.face(frame, DEEP, head, w + d)
    for shape, q in zip(w, shops):
        h.shopwin(shape, frame, q[4])
    for shape, q in zip(d, doors):
        h.door(shape, frame, q[3], .4, -.25, q[4])
    if inside:
        for shape in w:
            x0, _, x1, _ = shape.bounds
            if x1 - x0 > 1.2:
                h.cafe((x0 + x1) / 2, -1.1)
                h.goods(x0 + .15, x1 - .15, (1.8,), ("wood", "sash", "iron"), 4)
                h.lights(x0, x1, head - .45, n=2)


def board(h, name, h0, h1, x0=0, x1=None, d=.08):
    h.f.box(name, x0, h.W if x1 is None else x1, h0, h1, 0, d, (4,))


def text(h, word, frac0, frac1, h0, height, d, name="sash", thick=.14):
    h.sign(word, h.W * frac0, h.W * frac1, h0, h0 + height, d, name, thick)


GREEN, HEAD = (0xb4c0a6, 0, .9), 3.8
ROWS = ((4.25, 6.35), (7.45, 9.25), (10.3, 11.75))


def green(key, cols, blind=(), dark=(0x1e2625, 0, .6), extra=()):
    """One house of the pale green row. cols and blind are fractions of the width."""
    h = start(key, {"brick": GREEN, "dark": dark, "teal": (0x1f5a48, 0, .6), "pale": (0xc9cfcb, 0, .7), "brick:shade": (0x9ea98c, 0, .9)}, (0, 100, 0, -100))
    h.kx = h.W / 100
    W = h.W
    wins = [s.box(W * c - .42, a, W * c + .42, b) for c in cols for a, b in ROWS]
    blinds = [s.box(W * c - .22, a, W * c + .22, b) for c in blind for a, b in ROWS]
    base(h, "brick", HEAD, wins + blinds)
    h.glaze(wins, "brick", 3, 4)
    for b in blinds:
        h.f.reveal("brick", b, -.12, 0)
        h.f.relief("brick:shade", b, -.12, -.12, "none")
        x0, y0, x1, _ = b.bounds
        h.f.box("stone", x0 - .05, x1 + .05, y0 - .1, y0, 0, .07, (4,))
    return h


def finish(h, chim="brick"):
    h.chimneys(chim, h.H)
    h.save()
