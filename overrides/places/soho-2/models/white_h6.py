"""114 and 115: two white houses over one green shopfront."""
from util_h6 import *

C, G, A = "stucco", "sash:green", "sash:teal"
MATS = {C: (0xe6e1d3, 0, .85), G: (0x71875a, 0, .6), A: (0x1f7f7c, 0, .6), "stucco:in": (0xd9c49c, 0, .9),
        "wood": (0x6e4a2c, 0, .7), "lamp": (0xffd58a, 0, .4), "sash:gold": (0xe3cf8e, 0, .5)}
H = 12.7
ROWS = ((4.2, 5.95), (7.45, 8.75), (10.1, 11.35))


def upper(h, xs, holes):
    f = h.f
    ups = [W_(h, a, b, y0, y1) for a, b in xs for y0, y1 in ROWS]
    h.face(C, DEEP, H, holes + ups)
    for w in ups:
        h.win(w, C, 2, 3, -.15, C)
        h.lintel(C, w, .14, .04, .08)
    for y, d in ((6.7, .07), (9.4, .14)):
        f.box(C, 0, h.W, y, y + .22, 0, d, (4,))
    f.box(C, 0, h.W, H - .25, H, 0, .1, (4,))
    h.parapet(C, H, C)
    h.chimneys(C, H)
