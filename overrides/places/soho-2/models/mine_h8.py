from block import *

WARM = {"lamp": (0xffc060, 0, .4)}


def R(h, x0, x1, y0, y1):
    return h.rect(x0, x1, y0, y1)


def roof_edge(h, wall, H, cap="stone"):
    h.f.box(cap, 0, h.W, H, H + .08, -.5, .05)
