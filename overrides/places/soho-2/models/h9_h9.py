from block import *

IN = "stucco:in"


def start(key, mats, view, wall, head_px, H=None, roof="slate"):
    h = Block(key, BASE | {IN: (0xd9c7a4, 0, .8), "wood": (0x6e4a30, 0, .7), "lamp": (0xffc060, 0, .4)} | mats, [view], H)
    head = h.Y(head_px)
    for r in h.j["roofs"][1:]:
        r["height"] = max(r["height"], head + .3)
    h.body(wall, head, roof, inner=IN, floor="wood")
    return h, head


def R(h, x0, x1, y0, y1):
    return h.rect(x0, x1, y0, y1)


def wins(h, xs, y0, y1, arch=0):
    """arch is the rise of a curved head, in metres."""
    out = []
    for a, b in xs:
        w = h.rect(a, b, y0, y1)
        if arch:
            x0, h0, x1, h1 = w.bounds
            t = np.linspace(0, 1, 4)
            w = s.Polygon([(x0, h0), (x1, h0), *[(x1 - (x1 - x0) * q, h1 - arch + arch * 4 * q * (1 - q)) for q in t]])
        out.append(w)
    return out


def arches(h, name, shapes, thick=.2, d=.025):
    for w in shapes:
        x0, _, x1, h1 = w.bounds
        h.f.relief(name, w.buffer(thick, join_style="mitre").difference(w).intersection(s.box(x0 - thick, h1 - .22, x1 + thick, h1 + thick)), d, d)


def sills(h, shapes, name="stone"):
    for w in shapes:
        x0, h0, x1, _ = w.bounds
        h.f.box(name, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 4))
