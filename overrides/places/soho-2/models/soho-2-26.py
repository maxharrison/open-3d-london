from util_h1 import *

P, G = "stucco", "sash:green"
h = Block("26", BASE | {P: (0x9d9ea1, 0, .9), G: (0x155634, 0, .6), "in": (0xb07c50, 0, .8), "wood": (0x6e4428, 0, .7), "gold": (0xe8cc50, .1, .4),
                        "stone:leaf": (0x41632f, 0, .9), "lamp": (0xffc060, 0, .4)}, [(120, 432, 655, 62)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(525)
h.body(P, head, floor="wood")
ups = h.wins([(184, 238), (308, 365)], 147, 242) + h.wins([(181, 235), (306, 364)], 319, 417)
h.face(P, head, H, ups)
for i, w in enumerate(ups):
    h.win(w, P, 1, 2, -.14, "iron" if i < 2 else "stone")
    h.lintel(P, w, .16, .03, .03)
    x0, y0, x1, _ = w.bounds
    if i < 2:
        f.relief(P, s.Polygon([(x0 - .1, y0 - .1), (x0, y0 - .34), ((x0 + x1) / 2, y0 - .26), (x1, y0 - .34), (x1 + .1, y0 - .1)]), 0, .05)
h.parapet(P, H, "iron")
f.box("iron", X(411), X(417), Y(460), Y(72), 0, .1)
f.box("iron", 0, W, Y(446), Y(434), 0, .13)
for k in range(9):
    f.bump("stone:leaf", .3 + k * (W - .6) / 8, Y(431), .24, .06, .08, 4)
f.box(G, 0, W, Y(491), Y(456), 0, .07)
h.sign("MEDITERRANEAN CAFE", X(132), X(420), Y(486), Y(462), .09, "gold", .17)
for a in (182, 260, 340):
    h.lamp(a, 450, "stone")
op = s.box(X(135), .05, X(325), head - .05)
door = s.box(X(340), .05, X(402), Y(530))
h.face(G, DEEP, head, [op, door], .02)
h.door(door, G, G, 0, -.18, False, G)
x0, y0, x1, y1 = op.bounds
f.reveal(G, op, -.16, 0)
for x in (x0, x0 + .8, x1 - .9, x1 - .05):
    f.box(G, x, x + .05, y0, y1, -.16, -.11)
h.awning(G, X(122), X(428), Y(493), Y(510), .55, .22)
h.cafe(X(180), -.9)
h.cafe(X(265), -1.5)
h.goods(1.0, 4.0, (1.7,), ("sash", "gold", "wood"), 7)
h.lights(.6, 3.8, 2.1, -.8, 3)
h.save()
