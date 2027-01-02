from mine_h8 import *

B, K, Rd = "brick", "stucco:black", "brick:red"
h = Block("176", BASE | WARM | {B: (0x3b332d, 0, .9), Rd: (0x7c3a2c, 0, .9), K: (0x17181a, 0, .5), "wood": (0x5a4030, 0, .7), "sash:teal": (0x6f8a84, 0, .6), "gold": (0xc8a868, .3, .4), "in": (0xc8a070, 0, .9)},
          [(148, 422, 680, 20)], 11.6)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(505)
h.body(B, head, floor="wood")
cols = ((200, 260), (309, 371))
wins = [R(h, a, b, y0, y1) for y0, y1 in ((368, 443), (214, 300), (68, 148)) for a, b in cols]
h.face(B, head, H, wins)
for i, w in enumerate(wins):
    h.win(w, B, 3, 4, -.12, "stone")
    h.lintel(Rd, w, .28, .01, .08)
    if 2 <= i < 4:
        x0, y0, x1, y1 = w.bounds
        f.railing("iron", x0 - .1, x1 + .1, y0 - .05, y0 + .5, .09, .14)
f.box("gold", X(165), X(405), Y(320), Y(316), 0, .04)
f.box("gold", X(164), X(168), head + .6, Y(316), 0, .04)
club = R(h, 168, 216, 562, 662)
shop = R(h, 224, 322, 515, 660)
door = R(h, 332, 378, 560, 665)
h.face(K, DEEP, head, [club, shop, door], .02)
h.door(club, K, "sash:teal", 0, -.18, False, "iron")
h.shopwin(shop, K, 1, "iron")
h.door(door, K, "wood", 0, -.25, True, "iron")
f.box("iron", X(166), X(216), Y(552), Y(512), .02, .05)
f.box(K, X(334), X(378), Y(550), Y(515), .02, .06)
f.box(K, 0, W, head, Y(460), 0, .1)
f.box(K, 0, W, Y(460), Y(445), 0, .15)
for a, b in ((150, 165), (390, 420)):
    f.box(K, X(a), X(b), 0, head, .02, .1, (0, 4))
for c in (X(252), X(292)):
    f.bump("gold", c, Y(548), .14, -.14, .03, 6)
h.goods(X(228), X(318), (.9,), ("gold", "sash", "wood"), 5, -1.2)
h.lights(X(225), X(320), 2.6, -.8, 3)
roof_edge(h, B, H)
h.chimneys(B, H)
h.save()
