from lib_h9 import *

P, R = "stucco", "stucco:red"
h = Block("185", mats({P: (0xdcd8cd, 0, .85), R: (0x4c2024, 0, .7), "brick": (0x8a7a66, 0, .9)}), [(148, 405, 1075, 165)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(878)
h.body(P, head, inner=IN, floor="wood")
arches = []
for a, b in ((183, 227), (249, 295), (319, 367)):
    c, r = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
    arches.append(f.opening(c, r, Y(333), Y(248), True, 8))
trip = h.wins([(182, 229), (247, 295), (313, 362)], 418, 505) + h.wins([(182, 229), (247, 296), (313, 362)], 590, 685)
big = s.Polygon([(X(175), Y(866)), (X(374), Y(866)), (X(374), Y(775)), (X(366), Y(761)), (X(350), Y(755)), (X(199), Y(755)), (X(183), Y(761)), (X(175), Y(775))])
door = h.rect(266, 309, 953, 1075)
w1, w2 = h.rect(174, 260, 955, 1038), h.rect(314, 374, 955, 1038)
h.face(P, Y(866), H, arches + trip + [big])
h.face(R, DEEP, Y(866), [door, w1, w2, big])
for w in arches:
    h.win(w, P, 2, 2, -.2, "stone")
    f.relief("stone", w.buffer(.08).difference(w).intersection(s.box(0, Y(300), W, 99)), 0, .04)
for w in trip:
    h.win(w, P, 1, 2, -.18, None)
    x0, y0, x1, y1 = w.bounds
    f.box("stone", x0 - .04, x1 + .04, y1 + .05, y1 + .3, 0, .03, (4,))
h.win(big, P, 6, 3, -.15, None, "sash", False)
for a in (236, 306):
    f.box("sash", X(a), X(a + 6), Y(866), Y(756), -.15, -.08)
for py, out, t in ((692, .14, .22), (512, .09, .14), (342, .08, .1)):
    f.box("stone", X(168), X(385 if py != 692 else 405), Y(py) - t / 2, Y(py) + t / 2, 0, out, (4,))
f.box("stone", X(263), X(281), Y(730), Y(705), 0, .1)
f.box("stone", 0, W, Y(190), Y(182), 0, .08, (4,))
for a, b in ((148, 178), (375, 405)):
    f.box(P, X(a), X(b), H, H + .45, -.4, 0)
    f.box("stone", X(a), X(b), H + .45, H + .52, -.44, .04)
h.parapet(P, H)
for a, b in ((148, 170), (385, 405)):
    f.box(R, max(X(a), 0), min(X(b), W), 0, Y(862), 0, .05)
    f.box(R, max(X(a), 0), min(X(b), W), Y(885), Y(862), .05, .1)
board(h, None, 168, 385, 868, 932, R, d=.05)
h.sign("PETIT DEJEUNER", X(185), X(368), Y(905), Y(880), .05, "sash")
h.sign("CAFE AND SANDWICH BAR", X(188), X(365), Y(925), Y(911), .05, "sash") if False else None
h.awning(R, X(170), X(383), Y(936), Y(950), .34, .16)
h.shopwin(w1, R, 2, D)
h.shopwin(w2, R, 2, D)
h.door(door, R, R, .35, -.25, True, D)
for a, b in ((174, 260), (314, 374)):
    f.box(D, X(a), X(b), Y(1068), Y(1045), 0, .03)
inside(h, (R, "sash", "wood"))
f.box("lamp", X(225), X(232), Y(985), Y(978), -.9, -.85)
h.chimneys("brick", H)
h.save()
