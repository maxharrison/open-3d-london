from mine_h1 import *


def house(h, B, G, split, low, archx, top, archtop):
    """The white windows that the two dark brick twins share. Pixels of the caller's picture."""
    f, X, Y, W = h.f, h.X, h.Y, h.W
    t = h.rect(*top)
    m = h.rect(low[0], low[1], low[2], low[3])
    b = h.rect(low[0], low[1], low[4], low[5])
    arch = seg(h, archx[0], archx[1], archtop, low[5], (archx[1] - archx[0]) / 2, 6)
    allw = s.union_all([b, arch])
    return t, m, b, arch, allw


def draw(h, B, t, m, b, arch, allw):
    f = h.f
    h.face(B, h.split, h.H, [t, m, allw])
    # Top window, then the two white stucco bands with three windows each.
    h.win(t, "stucco", 6, 2, -.18, "sash", glass="glass")
    f.surround("sash", t, .11, 0, .06, False)
    for shape in (m, allw):
        x0, y0, x1, y1 = m.bounds if shape is m else b.bounds
        w = x1 - x0
        holes = [s.box(x0 + w * a, y0 + .07, x0 + w * c, y1 - .1) for a, c in ((.04, .23), (.66 - .27, .61), (.77, .96))]
        if shape is allw:
            ax0, _, ax1, ay1 = arch.bounds
            holes[1] = s.union_all([s.box(ax0 + .18, y0 + .07, ax1 - .18, ay1 - .42),
                                    s.Point((ax0 + ax1) / 2, ay1 - .42).buffer((ax1 - ax0) / 2 - .18, quad_segs=3)])
        f.relief("stucco", shape.difference(s.union_all(holes)), .02, .02, "none")
        f.reveal("stucco", shape, -.15, .02)
        f.relief("stucco", s.box(x0, y0, x1, y1), -.15, .02, "none") if False else None
        for q in holes:
            h.win(q, "stucco", 2, 2, -.15, None)
        f.box("sash", x0 - .08, x1 + .08, y0 - .1, y0, -.03, .11, (0, 4))
    f.relief("sash", arch.buffer(.1, join_style="mitre", mitre_limit=1.5).difference(arch).intersection(s.box(0, b.bounds[3], h.W, 99)), 0, .08)
