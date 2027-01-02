from util_h4 import *

C, U, IN = "stucco", "sash:blue", "stucco:in"
h = start("59", {C: (0xd3ccb6, 0, .85), U: (0x7fa9c4, 0, .7), IN: (0xe8dcc2, 0, .8), "red": (0xd4581f, 0, .6),
                 "wood": (0x9a6a3a, 0, .7), "green": (0x3c8a68, 0, .6), "gold": (0xd0b478, .2, .4)}, (177, 380, 565, 237), 8.4)
h.j["roofs"][1]["height"] = 9.8
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(448)
h.body(C, head, inner=IN, floor="wood")
ups = [px(h, a, b, 374, 430) for a, b in ((203, 235), (264, 296), (325, 358))] + [px(h, a, b, 281, 333) for a, b in ((233, 265), (294, 328))]
w1 = s.box(X(184), .5, X(245), Y(470))
w2 = s.box(X(249), .5, X(274), Y(470))
door = s.box(X(279), .05, X(304), Y(480))
w3 = s.box(X(311), .5, X(374), Y(470))
h.face(C, head, H, ups)
for w in ups:
    h.win(w, C, 2, 2, -.12, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.12, -.08)
    sill(h, w, C)
    ring(h, C, w, .08, .02)
f.box(C, 0, W, Y(352), Y(347), 0, .04)
f.box(C, 0, W, H - .03, H + .08, -.4, .07)
for a in (246, 309):
    for sh in ([(a + 5, 352), (a, 350), (a - 5, 354), (a - 3, 359), (a + 3, 362), (a + 5, 367), (a, 371), (a - 5, 369)],):
        f.relief("iron", s.LineString([(X(p), Y(q)) for p, q in sh]).buffer(.028, cap_style="flat"), .02, .03, "none")
# Set-back roof storey.
f.box("slate", X(262), W - .1, H - .3, H + .9, -2.4, -1.2)
f.box("sash", X(280), X(320), H + .25, H + .7, -1.2, -1.15)
f.box("glass", X(284), X(316), H + .3, H + .65, -1.15, -1.14)
# The light blue shop front.
h.face(U, DEEP, head, [w1, w2, door, w3])
f.cornice("stone", 0, W, Y(450), Y(437), .15, ends=False)
f.box(U, X(182), W, Y(470), Y(450), 0, .06)
h.sign("SUSHIDOG", X(245), X(336), Y(467), Y(452), .065, "red", .2)
for w, cols in ((w1, 4), (w2, 2), (w3, 4)):
    h.win(w, U, cols, 3, -.16, None, U, False, "clear")
    x0, y0, x1, _ = w.bounds
    f.box(U, x0, x1, .1, .45, 0, .03, (0, 4))
    f.box("stone", x0 - .04, x1 + .04, y0 - .06, y0, 0, .07, (4,))
h.door(door, U, "red", .3, -.3, True, U)
# The white column at the left.
f.box("sash", X(176), X(184), 0, .35, 0, .14, (0,))
f.lathe("sash", X(180), .04, [(.1, .35), (.085, Y(448))], 10)
f.box("sash", X(174), X(188), Y(448), Y(438), 0, .15)
for c in (1.0, 3.7):
    h.cafe(c, -.7)
    h.cafe(c + .2, -1.6)
h.goods(.5, 4.3, (1.6,), ("sash", "green", "red", "wood"), 9)
h.lights(.5, 4.4, 2.2, -.9, 4)
h.save()
