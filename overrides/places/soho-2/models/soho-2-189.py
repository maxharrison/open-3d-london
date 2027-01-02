from h9_h9 import *
C, K = "stucco", "sash:black"
h, head = start("189", {C: (0xdeddd6, 0, .85), K: (0x1d1e20, .1, .4), "gold": (0xd0b060, .2, .5), "green": (0x44683c, 0, .7),
                        "stone:pale": (0xc9cdcb, 0, .6)}, (110, 405, 1042, 8), C, 880)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
a1, a2 = R(h, 135, 376, 730, 872), R(h, 152, 372, 548, 686)
ups = [R(h, 145, 372, 388, 468), R(h, 145, 372, 213, 338), R(h, 145, 372, 47, 168)]
h.face(C, Y(880), H, [a1, a2] + ups)
h.win(a1, C, 3, 1, -.18, None, K, False)
x0, h0, x1, h1 = a1.bounds
a, b = x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3
ring = s.Point((a + b) / 2, h1 - .9).buffer((b - a) / 2 + .03, quad_segs=4)
f.relief(K, ring.difference(ring.buffer(-.06)).intersection(s.box(a, h1 - .9, b, h1)), -.17, -.15, "none")
h.win(a2, C, 4, 1, -.18, None, K, False)
f.box(K, a2.bounds[0], a2.bounds[2], a2.bounds[3] - .45, a2.bounds[3] - .4, -.18, -.14)
for w in ups:
    h.win(w, C, 4, 1, -.16, "stucco", "sash")
    x0, h0, x1, h1 = w.bounds
    f.box("sash", x0, x1, h1 - .5, h1 - .43, -.16, -.12)
for py in (715, 530, 480, 355, 190):
    h.band(C, py, .1, .08)
for a, b in ((118, 136), (378, 398)):
    f.box(C, X(a), X(b), Y(715), Y(540), 0, .05, (4,))
for py in (510, 360):
    f.lathe(C, W / 2, -.04, [(.22, Y(py)), (.14, Y(py - 12)), (.02, Y(py - 16))], 6)
f.cornice(C, 0, W, H - .35, H - .05, .18, ends=False)
h.parapet(C, H)
door, w1, w2, w3 = R(h, 135, 172, 925, 1030), R(h, 190, 224, 915, 1012), R(h, 228, 336, 915, 1012), R(h, 340, 367, 920, 1012)
h.face(K, DEEP, Y(880), [door, w1, w2, w3])
h.door(door, K, "stone:pale", .45, -.2, frame=K)
f.relief("stone:pale", w1, -.14, -.14, "none")
f.reveal(K, w1, -.14)
h.shopwin(w2, K, 3, K)
h.shopwin(w3, K, 1, K)
f.box(K, X(236), X(326), Y(977), Y(949), -.12, -.08)
h.sign("NATIVE", X(241), X(322), Y(973), Y(954), -.08 + .001, "sash", .19)
h.sign("145", X(146), X(168), Y(906), Y(890), .01, "sash", .14)
h.cafe(X(250), -1.2)
h.cafe(X(320), -1.2)
h.lights(.3, W - .3, head - .2)
h.pots(X(240), X(330), .9, 3, -.5)
h.chimneys(C, H)
h.save()
