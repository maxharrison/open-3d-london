from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


C, K, D, R = "stone", "iron", "stone:dark", "sash:red"
h = Big("219", BASE | {C: (0xcbc3b7, 0, .8), D: (0x8e877c, 0, .9), R: (0x8c2326, 0, .6), "wood": (0x5f4330, 0, .7), "in": (0xb59c80, 0, .9), "lamp": (0xffc878, 0, .5)},
        {"a": ("219a", "219a", 1.75, 18.35)})
h.mass([(h.zone("a", -9, 40, 2, 60), 19.2, "slate", "slate"), (None, 13.2, C, "slate")], [("a", .5, 12.1, 3.5, "in", "wood")])
f = h.use("a")
X, W = h.X, h.W
cs = [X(c) for c in (3.95, 5.85, 8.1, 10.0, 11.9, 14.3, 16.2)]
holes = []


def curved(c, half, y0, y1, rise=.2):
    t = np.linspace(1, -1, 6)
    return s.Polygon([(c - half, y0), (c + half, y0), *[(c + half * q, y1 - rise * q * q) for q in t]])


for i, c in enumerate(cs):
    mid = 2 <= i <= 4
    for k, w in enumerate((s.box(c - .5, 4.75, c + .5, 6.5), curved(c, .5, 8.15, 9.85), s.box(c - .5, 11.35, c + .5, 12.85))):
        holes.append(w)
        h.pane(w, C, 1, 2, -.28, sill=None, split=.5)
        x0, y0, x1, y1 = w.bounds
        o = curved(c, .68, y0, y1 + .2, .22) if k == 1 else s.box(c - .68, y0, c + .68, y1 + .18)
        f.relief(C, o.difference(w), .07, .07, "none")
        if k == 0:
            f.box(C, c - .74, c + .74, 6.68, 6.82, 0, .2, (4,))
        if k < 2 and not (mid and k == 0):
            f.box(C, c - .1, c + .1, y1 + .02, y1 + .5, 0, .2, (4,))
        if k == 1 and mid:
            f.garland(C, c - .35, c + .35, 10.3, -.1, .05, .16, 3)
            f.relief(C, h.segment(c - .6, c + .6, 10.5, .2, .12, 4), .05, .3)
for c in (cs[2], cs[4]):
    f.gable(C, c - .7, c + .7, 7.0, .36, 0, .24)
f.garland(C, cs[3] - .28, cs[3] + .28, 7.0, -.25, .05, .24, 4)
f.bump(C, cs[3], 7.1, .3, .05, .25)
h.face(C, 3.9, 13.5, holes)
# Four strips of blocks, and the cornices that step out over them.
P = [(0, .85), (X(6.85), X(7.35)), (X(12.75), X(13.25)), (W - .85, W)]
for a, b in P:
    for y0, y1, n in ((4.5, 7.3, 7), (8.05, 10.5, 6), (11.3, 13.1, 5)):
        quoin(a, b, y0, y1, n)
for c in (X(9.05), X(10.95)):
    for y0, y1, n in ((4.75, 6.9, 6), (8.15, 9.7, 5), (11.3, 13.0, 5)):
        quoin(c - .1, c + .1, y0, y1, n, .09)
for y0, y1, out in ((7.4, 8.0, .36), (10.6, 11.2, .36), (13.0, 13.7, .5)):
    f.cornice(C, 0, W, y0, y1, out)
    for a, b in ((0, .9), (P[1][0], P[2][1]), (W - .9, W)):
        f.box(C, a, b, y1 - .28, y1 + .03, 0, out + .14, (4,))
f.box(C, 0, W, 4.55, 4.7, 0, .14, (4,))
f.cornice(C, 0, W, 3.8, 4.2, .27)
# The long dark front of the bar, and the passage at the right.
win, door = h.R(2.35, 15.35, 1.0, 3.25), h.R(16.35, 17.45, .05, 3.2)
h.face(C, DEEP, 3.9, [win, door])
h.shopwin(win, K, 6, K)
f.box(K, *win.bounds[::2], 2.65, 2.72, -.15, -.09, (4,))
h.leaves(door, C, K, 1, d=-.35, glass=None)
for a, b in ((2.3, 6.3), (6.4, 10.8), (10.9, 15.4)):
    f.box(R, X(a), X(b), 3.28, 3.62, 0, .2, (4,))
for a, b in ((0, X(2.25)), (X(15.45), X(16.2)), (X(17.6), W)):
    f.box(C, a, b, 0, .5, 0, .2, (4,))
    f.box(C, a, b, 3.3, 3.75, 0, .2, (4,))
    f.box(C, a, b, .5, 3.3, 0, .1, (0, 1, 4))
for c in (2.05, 15.75):
    f.box("lamp", X(c) - .07, X(c) + .07, 2.0, 2.6, .1, .2, (4,))
f.box(C, X(2.3), X(15.4), .88, 1.0, 0, .14, (4,))
for c in (1.8, 6.6, 11.0):
    h.cafe(c, -.95, "wood")
h.counter(3.0, 9.0)
h.goods(3.0, 9.0, (1.6, 2.1), ("lamp", R, "sash"), 10)
h.lights(1, 11.6, 2.95, -1.1, 7)
h.save()
