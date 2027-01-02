"""Green's Court: the same pale brick front with red segmental arches, 110 and 112."""
from block import *

B, R, IN, D = "brick", "brick:red", "stucco:in", "sash:dark"


def house(key, px, extra):
    return Block(key, BASE | {B: (0xaca084, 0, .9), R: (0x93604f, 0, .9), IN: (0xd8ccb4, 0, .8), D: (0x26282a, 0, .6), "wood": (0x7a5232, 0, .7)} | extra, [px], 13.0)


def arched(h, a, b, sill, spring, crown):
    X, Y = h.X, h.Y
    t = np.linspace(0, 1, 7)
    return s.Polygon([(X(a), Y(sill)), (X(b), Y(sill))] + [(X(b) + (X(a) - X(b)) * q, Y(spring) + (Y(crown) - Y(spring)) * 4 * q * (1 - q)) for q in t])


def upper(h, ws, shop, head_px, cornice_px):
    h.body(B, h.Y(head_px), inner=IN, floor="wood")
    f = h.f
    h.face(B, DEEP, h.H, ws + shop)
    for w in ws:
        h.win(w, B, 4, 2, -.17, None)
        x0, y0, x1, y1 = w.bounds
        f.relief(R, w.buffer(.24, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, y1 - .25, h.W, 99)), .02, .04)
        f.box(D, x0 - .12, x1 + .12, y0 - .16, y0, 0, .12)
    for py in cornice_px:
        f.box(R, 0, h.W, h.Y(py + 6), h.Y(py - 6), 0, .025, (4,))
    f.row(R, 0, h.W, .3, .15, h.H - .42, h.H - .25, 0, .1)
    f.box(R, 0, h.W, h.H - .25, h.H - .05, 0, .16)
    h.parapet(B, h.H)
