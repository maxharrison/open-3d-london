from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def word(text, x0, x1, h0, h1, d, name, thick):
    """Letters with cleaner edges than sign()."""
    h.f.relief(name, letters.text(text, x0, x1, h0, h1, thick).simplify(.01), d + .015, d + .015, "none")


B, C, K = "brick", "stone", "iron"
h = Big("181", BASE | {B: (0xa08c6c, 0, .9), C: (0xdedad2, 0, .8), "stone:lintel": (0xa9a08f, 0, .8)}, {"a": ("181a", "181a", .7, 28.7)})
h.mass([(h.zone("a", -9, 60, -1, 8), 13.4, B, "slate"), (None, 11.5, B, "slate")])
f = h.use("a")
X, W = h.X, h.W
pil = [(1.6, .7), (4.0, .6), (6.75, .6), (8.87, .36), (10.75, .36), (13.0, .48), (15.3, .45), (18.95, .45), (21.3, .45), (23.3, .45), (25.3, .45), (27.9, .7)]
gaps = [(a + p, b - q) for (a, p), (b, q) in zip(pil, pil[1:])]
holes = []
for i, (a, b) in enumerate(gaps):
    if i == 6:
        continue
    c, half = X((a + b) / 2), min((X(b) - X(a)) / 2 - .1, .55)
    for y0, y1, split in ((1.2, 4.0, .5), (5.3, 8.35, .55)):
        w = s.box(c - half, y0, c + half, y1)
        holes.append(w)
        h.pane(w, C, 2, 2, -.25, sill=None, split=split, edge=.09, bar=.07)
    w = s.box(c - half, 10.45, c + half, 12.0)
    holes.append(w)
    h.pane(w, C, 1, 4, -.25, sill=None)
    x0, x1 = X(a), X(b)
    f.box(C, x0, x1, 5.14, 5.3, 0, .14, (4,))
    f.box(C, x0, x1, 4.02, 4.3, 0, .14, (4,))
    f.relief(C, s.box(c - .38, 4.55, c + .38, 4.85), .03, .03, "none")
    f.box(C, x0, x1, 1.02, 1.2, 0, .14, (4,))
    f.relief(C, s.union_all([s.box(x0, y, x1, z) for y, z in ((1.2, 4.05), (5.3, 8.88), (10.1, 12.4))]).difference(s.union_all(holes)), .02, .02, "none")
# The middle bay: an arch over the entrance.
a, b = gaps[6]
arch = h.arch(16.0, 18.0, 3.95, 8.15, 10)
door = h.R(15.85, 18.35, .05, 3.0)
top = h.R(15.95, 18.2, 10.4, 12.1)
holes += [arch, door, top]
h.pane(top, B, 1, 1, -.25, sash=C, sill=C)
h.pane(arch, C, 3, 3, -.25, sill=None, edge=.09, bar=.08)
c, half = X(17.0), X(18.0) - X(17.0)
f.relief(C, h.arch(15.72, 18.28, 3.95, 8.42, 10).difference(arch), 0, .12)
f.relief(C, h.R(15.75, 18.5, 7.15, 8.88).difference(h.arch(15.72, 18.28, 3.95, 8.42, 10)), .03, .03, "none")
f.box(C, c - .13, c + .13, 8.1, 8.6, 0, .2, (4,))
for q in (-1, 1):
    f.box(C, c + q * (half + .13) - .17, c + q * (half + .13) + .17, 6.95, 7.15, 0, .2, (4,))
f.box(C, c - half - .4, c + half + .4, 3.72, 3.95, 0, .22, (4,))
f.box("stone:lintel", X(15.75), X(18.45), 3.0, 3.72, 0, .12, (4,))
word("INDEX VENTURES", X(15.9), X(18.3), 3.25, 3.48, .12, K, .035)
h.leaves(door, K, K, 2, d=-.35, low=.1, top=.1)
h.face(B, DEEP, 13.4, holes)
# Brick pilasters with white heads, through both floors and again in the attic.
for k, (p, w) in enumerate(pil):
    l, r = max(X(p - w), 0), min(X(p + w), W)
    f.box(B, l, r, 0, 8.45, 0, .14, (0, 1, 4))
    f.box(C, l - .03, r + .03, 8.4, 8.58, 0, .2, (4,))
    f.box(C, l - .06, r + .06, 8.68, 8.9, 0, .28, (4,))
    f.box(C, l, r, 8.55, 8.7, 0, .16, (4,))
    f.box(B, l + .05, r - .05, 10.3, 12.35, 0, .12, (0, 1, 4))
    f.box(C, l, r, 12.3, 12.6, 0, .26, (4,))
    if k in (1, 2, 5, 6, 7, 8):         # the entablature steps out over these
        f.box(C, l, r, 8.9, 9.85, 0, .22, (4,))
        f.box(C, l - .1, r + .1, 9.85, 10.15, 0, .5, (4,))
        f.box(C, l, r, 12.6, 13.4, 0, .3, (4,))
        f.box(C, l - .1, r + .1, 13.4, 14.25, 0, .7, (4,))
f.box(C, 0, W, 8.85, 9.75, 0, .1, (4,))
f.cornice(C, 0, W, 9.65, 10.15, .38)
f.box(C, 0, W, 12.35, 13.3, 0, .12, (4,))
f.cornice(C, 0, W, 13.2, 14.1, .55)
for a, b in ((0, X(15.7)), (X(18.5), W)):
    f.railing(K, a, b, .15, 1.65, .25, .28)
    f.box(K, a, b, 0, .15, .16, .26, (4,))
h.flue(B, "a", 0, .8, 3.5, 6.5, 13.3, 17.5, 4)
h.flue(B, "a", 0, .7, 1.0, 2.0, 13.3, 15.7, 2)
h.save()
