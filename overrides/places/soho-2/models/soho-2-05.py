from util_h1 import *

P, K = "stucco", "stucco:black"
h = Block("05", BASE | {P: (0xe6e5e6, 0, .85), K: (0x222226, 0, .7), "stone:grey": (0xb4b3b4, 0, .8), "in": (0x8a7e6c, 0, .9), "wood": (0x5a402c, 0, .7)},
          [(135, 422, 845, 205)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
G = "stone:grey"
head = Y(665)
h.body(P, head)
ups = h.wins([(194, 260), (297, 362)], 294, 355) + h.wins([(192, 258), (294, 358)], 425, 493) + h.wins([(188, 250), (288, 350)], 564, 655)
h.face(P, head, H, ups)
for w in ups:
    h.win(w, P, 3, 4, -.14, G)
    h.lintel(G, w, .24, .03, .05)
f.cornice(P, 0, W, Y(522), Y(508), .13, ends=False)
f.row(G, 0, W, .22, .1, Y(530), Y(522), 0, .08)
h.parapet(P, H, G)
f.box("red:alarm" if False else G, X(385), X(397), Y(655), Y(637), 0, .08)
win = s.box(X(180), Y(800), X(253), Y(715))
door = s.box(X(262), .05, X(305), Y(712))
side = s.box(X(343), .05, X(380), Y(730))
h.face(K, DEEP, head, [win, door, side], .02)
f.box(K, X(178), X(308), Y(708), Y(678), 0, .08)
h.shopwin(win, K, 2, "iron")
h.door(door, K, K, .3, -.2, True, "iron")
h.door(side, K, "iron", 0, -.35, False, "sash")
h.counter(X(185), X(255), "stone", "wood", -1.7)
f.railing("iron", X(155), X(240), 0, Y(790), .12)
for k in range(8):
    f.box(K if k % 2 else "sash", X(240) + k * (W - X(240) - .1) / 8, X(240) + (k + 1) * (W - X(240) - .1) / 8, -.03, .02, 0, .1, (0, 3, 4, 5))
h.save()
