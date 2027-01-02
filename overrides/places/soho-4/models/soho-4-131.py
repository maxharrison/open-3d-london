from util_h7 import *

B, T, IN = "brick", "stucco:shop", "stucco:in"
h = Block("131", BASE | {B: (0x706252, 0, .9), IN: (0x8c3c26, 0, .8), T: (0xa9573c, 0, .8), "brick:dark": (0x524638, 0, .9),
                         "sash:dark": (0x1e1a18, 0, .6), "wood": (0x6a4428, 0, .7), "green": (0x35582c, 0, .8), "red": (0x8c2c28, 0, .6),
                         "lamp": (0xffb048, 0, .4)}, [(120, 445, 945, 225)], 14.7)
f, X, Y, W = h.f, h.X, h.Y, h.W
TOP, H = 16.2, h.H
D = "sash:dark"
head = Y(745)
h.body(B, head, inner=IN, floor="wood", cap=2)
ups = [(h.rect(190, 379, 391, 492), 2), (h.rect(189, 378, 584, 672), 2)]
shop = s.box(X(150), .06, X(420), Y(752))
h.face(B, DEEP, H, [w for w, _ in ups] + [shop, s.box(X(172), Y(292), X(390), H + 1)])
for w, _ in ups:
    x0, y0, x1, y1 = w.bounds
    mid = (x0 + x1) / 2
    for a, b in ((x0, mid - .09), (mid + .09, x1)):
        h.win(s.box(a, y0, b, y1), B, 2, 1, -.15, None)
        f.box("sash", a, b, y1 - .42, y1 - .36, -.15, -.11, (4, 3, 5))
    f.box("sash", mid - .09, mid + .09, y0, y1, -.15, 0, (0, 1, 4))
    f.box("stone", x0 - .1, x1 + .1, y0 - .12, y0, 0, .1, (4,))
    f.box("brick:dark", x0 - .15, x1 + .15, y1 + .02, y1 + .34, 0, .02, (4,))
    f.box("stone", x0 - .2, x1 + .2, y1 + .34, y1 + .43, 0, .08, (4,))
for a, b in ((180, 380), (180, 380)):
    pass
f.box("brick:dark", X(180), X(385), Y(570), Y(500), 0, .015, (4,))
h.parapet(B, H, "stone")
# The attic storey stands above the brick front.
f.box(B, X(172), X(390), Y(292), TOP - .1, -1.6, -.25, (0,))
for a, b in ((190, 271), (286, 374)):
    w = h.rect(a, b, 196, 288)
    f.relief("glass", w, -.2, -.2, "none")
    f.box("sash", w.bounds[0], w.bounds[2], w.bounds[3] - .06, w.bounds[3], -.2, -.14)
    for x in (w.bounds[0], (w.bounds[0] + w.bounds[2]) / 2 - .03, w.bounds[2] - .06):
        f.box("sash", x, x + .06, w.bounds[1], w.bounds[3], -.2, -.14, (0, 1, 4))
for a, b in ((172, 190), (271, 286), (374, 390)):
    f.box("stone", X(a), X(b), Y(292), TOP - .1, -.25, -.05)
f.box("stone", X(170), X(392), TOP - .1, TOP, -1.6, 0)
f.box("stone", X(170), X(392), Y(296), Y(288), -.25, .06)
# The salmon shop front with its carved brackets.
h.face(T, 0, Y(702), [shop], .02)
for a, b in ((122, 148), (421, 446)):
    f.box(T, X(a), X(b), 0, Y(755), .02, .1, (4,))
    f.box(T, X(a - 6), X(b + 4), Y(755), Y(700), 0, .14)
    f.bump(T, (X(a) + X(b)) / 2, Y(690), .16, .04, .1, 6)
    f.box(T, X(a), X(b), 0, .35, .1, .13, (4,))
f.box(T, 0, W, Y(752), Y(706), .02, .06)
f.cornice(T, 0, W, Y(712), Y(698), .15, ends=False)
h.sign("EL POLLOTE", X(220), X(345), Y(743), Y(722), .075, D, .15)
plants(h, X(145), X(420), Y(698), .06, n=11)
for a in (185, 265, 347):
    h.lamp(a, 712, "stone")
f.box(D, X(150), X(420), Y(766), Y(752), 0, .09)
x0, y0, x1, y1 = shop.bounds
f.reveal(T, shop, -.2, 0)
for x in (x0, x0 + .55, x1 - 1.15, x1 - .07):
    f.box(D, x, x + .07, y0, y1, -.22, -.15, (0, 1, 4))
f.relief("clear", s.box(x0, y0, x0 + .55, y1), -.19, -.19, "none")
f.relief("clear", s.box(x1 - 1.08, y0, x1, y1), -.19, -.19, "none")
h.counter(3.2, 5.0, "stone", "wood")
h.goods(1.0, 4.8, (1.5, 1.95), ("sash", "red", "wood", "lamp"), 8)
h.cafe(1.4, -.9)
h.cafe(2.9, -1.3)
for a in (.9, 2.2, 3.4, 4.5):
    f.bump("lamp", a, 1.9, .12, -1.5, .12, 6)
for a in (145, 405):
    f.box("iron", X(a), X(a + 14), Y(640), Y(622), 0, .13)
h.f.box(B, W - .45, W, H, H + 1.2, -6.0, -5.5, (0,))
h.save()
