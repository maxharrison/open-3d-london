from h9_h9 import *
B, C, K, G = "brick", "stucco", "sash:black", "sash:green"
h, head = start("184", {B: (0x4f4236, 0, .9), C: (0xe6e2d6, 0, .85), K: (0x2a1e1a, 0, .5), G: (0x4c6a48, 0, .6),
                        "gold": (0xcdb070, .3, .4), "red": (0xb03a34, 0, .6), "green": (0x3f6236, 0, .8)},
                (121, 389, 672, 15), C, 500)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
top = wins(h, [(177, 225), (292, 342)], 83, 167, .08)
mid = wins(h, [(177, 226), (292, 342)], 220, 308, .14)
low = wins(h, [(175, 227), (287, 337)], 372, 446, .14)
h.face(B, Y(198), H, top)
h.face(C, Y(488), Y(198), mid + low)
for w in top:
    h.win(w, B, 2, 3)
for w in mid:
    h.win(w, C, 2, 2)
for w in low:
    h.win(w, C, 2, 2, wood=G)
arches(h, K, top, .15)
h.band(C, 198, .08, .04)
h.band(C, 345, .08, .05)
f.cornice(C, 0, W, Y(497), Y(486), .14, ends=False)
h.parapet(B, H)
for a, b in ((163, 229), (278, 344)):
    f.box(K, X(a), X(b), Y(472), Y(450), 0, .14, (4,))
    for k in range(5):
        c = X(a) + (k + .5) * (X(b) - X(a)) / 5
        f.bump("green", c, Y(447), .13, .08, .06, 4)
        f.bump("red", c + .05, Y(441), .07, .13, .02, 3)
for a in (195, 310):
    f.lathe("iron", X(a), .03, [(.11, Y(382)), (.02, Y(372))], 6)
shop = [R(h, 148, 203, 548, 672), R(h, 215, 305, 570, 642), R(h, 323, 358, 570, 672)]
h.face(K, DEEP, Y(488), shop)
h.door(shop[0], K, K, .45, -.25, True, K)
h.shopwin(shop[1], K, 3, K, 2)
h.door(shop[2], K, "wood", .0, -.3, frame=K)
f.box(C, X(215), X(305), .04, Y(642), -.16, -.05, (0,))
for a, b in ((121, 138), (361, 387)):
    f.box(C, X(a), X(b), 0, Y(497), 0, .08, (0, 4))
f.box(K, X(138), X(366), Y(546), Y(505), 0, .07)
h.sign("ST MORITZ RESTAURANT", X(144), X(360), Y(537), Y(517), .075, "gold", .14)
for a in (127, 380):
    f.lathe("green", X(a), .06, [(.05, Y(555)), (.14, Y(540)), (.12, Y(522)), (.02, Y(515))], 6)
h.cafe(X(262), -1.2)
h.lights(.3, W - .3, head - .2)
h.goods(.5, W - .5, (1.6,), ("wood", "sash", "red"), 6)
h.chimneys(B, H)
h.save()
