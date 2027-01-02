from mine_h8 import *

D, Yl = "stucco:dark", "sash:yellow"
h = Block("163", BASE | WARM | {D: (0x1d1e21, 0, .6), Yl: (0xd8b820, 0, .6), "red": (0xd83028, 0, .5), "wood": (0x8a5c38, 0, .7), "green": (0x3f7a3a, 0, .8), "in": (0xb8382c, 0, .9)},
          [(188, 414, 590, 320)], 5.7)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(428)
h.body(D, head, floor="wood")
open_ = R(h, 198, 368, 445, 578)
side = R(h, 378, 408, 440, 578)
h.face(Yl, DEEP, head, [open_, side])
h.shopwin(open_, Yl, 4, "iron")
h.shopwin(side, Yl, 2, "iron", 3)
h.face(D, head, H, [], .03)
f.box("sash", X(195), X(398), Y(414), Y(410), .03, .06)
h.sign("SHAM'S", X(215), X(300), Y(396), Y(372), .06, "red", .18)
h.sign("HALAL FOOD", X(304), X(402), Y(392), Y(379), .06, Yl, .16)
for c in (.9, 2.3):
    h.cafe(c, -1.0)
f.box("green", X(320), X(355), .9, 2.4, -2.44, -2.38)
h.lights(.4, 3.4, 2.5, -.9, 3)
roof_edge(h, D, H, "iron")
h.chimneys(D, H)
h.save()
