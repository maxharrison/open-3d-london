from util_h1 import *

W_, B = "stucco", "sash:dark"
h = Block("02", BASE | {W_: (0xd8b48a, 0, .85), "stucco:trim": (0xb98f6c, 0, .85), "in": (0xe0d8c8, 0, .9), B: (0x222428, 0, .6)},
          [(122, 458, 700, 88)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
T = "stucco:trim"
h.body(W_, 3.2)
ups = h.wins([(165, 222), (261, 315), (357, 411)], 145, 245) + h.wins([(160, 216), (255, 310), (350, 405)], 336, 440)
h.face(W_, DEEP, H, ups)
for w in ups:
    h.win(w, W_, 3, 4, -.14, T)
    x0, y0, x1, y1 = w.bounds
    f.relief(T, s.Polygon([(x0 - .06, y1 + .02), (x1 + .06, y1 + .02), (x1 + .06, y1 + .22), ((x0 + x1) / 2, y1 + .3), (x0 - .06, y1 + .22)]), 0, .04)
for py, t in ((118, .09), (245, .09), (300, .09), (440, .09)):
    h.band(T, py + 4, t, .07)
for py in (264, 460):
    for a in (165, 261, 355):
        f.box(T, X(a), X(a + 58), Y(py), Y(py) + .04, 0, .03, (4,))
for py in (264, 460):
    for a in (165, 261, 355):
        pts = [(X(a + 4 + k * 6.25), Y(py - 6 + (0, -3, 2, -1, 4, -1, 2, -3, 0)[k])) for k in range(9)]
        for p, q in zip(pts, pts[1:]):
            line(f, T, p, q, .04, .015)
f.row(T, 0, W, .3, .14, Y(110), Y(101), 0, .08)
f.cornice(T, 0, W, Y(100), Y(80), .15, ends=False)
# Gable with its window.
gw = h.rect(243, 343, 6, 38)
gable = s.Polygon([(0, H), (W, H), (W, Y(45)), (X(420), Y(25)), (X(360), Y(-20)), (X(220), Y(-20)), (X(160), Y(25)), (0, Y(45))])
f.relief(W_, gable.difference(gw), 0, 0, "none")
f.relief(W_, gable, -.35, 0, "all", False)
h.win(gw, W_, 6, 2, -.12, T)
f.box(T, X(232), X(355), Y(0), Y(-6), 0, .08)
for a in (127, 432):
    f.box(T, X(a), X(a + 22), H, Y(12), -.3, .08)
    f.box(T, X(a), X(a + 22), Y(118), Y(100), 0, .1)
# Behind the van: a blank board and plain wall.
f.box(B, 0, W, Y(500), Y(478), 0, .08)
h.save()
