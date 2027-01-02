from block import *

B, BR, W_, IN = "brick", "brick:red", "stucco", "stucco:in"
h = Block("86", BASE | {B: (0x584840, 0, .9), BR: (0x6c463c, 0, .9), W_: (0xdcdcd4, 0, .85), IN: (0xd8b890, 0, .8),
                        "wood": (0x7a5434, 0, .7), "iron": (0x23262a, .3, .5), "green": (0x2c8c48, 0, .6), "red": (0xc86428, 0, .6)},
          [(100, 670, 805, -46), (162, 455, 775, 75)])
H = h.H
head = h.use(1).Y(592)
h.body(B, head, inner=IN, floor="stone")
# The side wall on Richmond Buildings.
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
door = h.rect(404, 466, 612, 805)
small = h.rect(516, 592, 608, 668)
wins = [h.rect(502, 560, 385, 488), h.rect(488, 540, 158, 240), h.rect(365, 420, -40, 20), h.rect(490, 545, -40, 15)]
h.face(B, DEEP, H, [door, small] + wins)
for w in wins:
    h.win(w, B, 2, 2, -.14)
    h.lintel(BR, w, .25, .02, .08)
h.win(small, B, 3, 2, -.14, "stone", "iron")
h.lintel(BR, small, .22, .02, .08)
h.door(door, B, "iron", .6, -.2, False, "iron", "sash")
h.parapet(B, H)
f.box("stone", X(232), X(268), Y(542), Y(494), 0, .05)
f.box("sash", X(108), X(176), Y(556), Y(518), 0, .04)
f.box("sash", X(120), X(172), Y(656), Y(606), 0, .03)
f.beam("sash", (X(462), H), (X(476), Y(310)), .13, .1, .07)
f.beam("sash", (X(476), Y(310)), (W, Y(385)), .13, .1, .07)
f.box(B, 0, W, 0, .45, 0, .04, (0, 4))
# The front on Dean Street.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = ((205, 256), (287, 338), (369, 424))
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((160, 240), (314, 404), (468, 556)) for a, b in cols]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 3, 2, -.13, None)
    h.lintel(BR, w, .28, .02, .06)
    f.box("stone", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[1] - .08, w.bounds[1], -.05, .06, (0, 4))
h.parapet(B, H)
f.box("iron", .1, W - .1, H + .38, H + .42, -.2, -.16)
for k in range(5):
    c = .2 + k * (W - .4) / 4
    f.box("iron", c - .02, c + .02, H, H + .38, -.2, -.16, (0, 1))
shop = h.rect(194, 340, 640, 735)
d = s.box(X(362), .05, X(414), Y(655))
sign = h.rect(365, 416, 622, 652)
h.face(W_, DEEP, head, [shop, d, sign], .03)
h.shopwin(shop, W_, 2, "sash")
h.door(d, W_, "sash", 0, -.25, True)
f.relief("sash", sign, .02, .02, "none")
f.cornice(W_, 0, W, Y(592), Y(576), .14, ends=False)
f.box("sash", X(185), X(430), Y(622), Y(594), .03, .08)
h.sign("SOHO CANNA MUSEUM", X(200), X(415), Y(618), Y(600), .083, "sash", .17)
f.box("iron", X(163), X(206), Y(565), Y(505), 0, .05)
f.box("green", X(247), X(290), Y(672), Y(652), -.2, -.17)
for a in (200, 288):
    f.box("red", X(a), X(a + 38), Y(730), Y(702), -.22, -.19)
h.goods(.8, 3.4, (1.1, 1.7), ("green", "red", "sash"), 6)
h.lights(.8, 4.4, 2.3, -.9, 3, "sash")
h.save()
