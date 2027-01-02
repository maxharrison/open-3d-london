from lib_h9 import *

B, G, A = "brick", "stucco:grey", "sash:gold"
h = Block("209", mats({B: (0x6c4a3e, 0, .9), G: (0xaaaca8, .2, .55), A: (0xd8cfae, .1, .5)}), [(137, 435, 862, 52)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(695)
h.body(B, head, inner=IN, floor="wood")
wins = []
for y0, y1, dx in ((90, 170, 0), (238, 316, 4), (383, 461, 9), (524, 598, 13)):
    wins += h.wins([(196 + dx, 268 + dx), (294 + dx, 367 + dx)], y0, y1)
strip = s.box(X(172), Y(606), X(394), Y(60))
shop, door = h.rect(200, 345, 700, 806), h.rect(355, 404, 700, 820)
h.face(B, Y(606), H, [strip])
h.face(G, Y(606), Y(60), wins) if False else None
f.relief(G, strip.difference(s.union_all(wins)), 0, 0, "none")
for w in wins:
    h.win(w, G, 1, 1, -.1, None, "sash", False)
    x0, y0, x1, y1 = w.bounds
    for k in (.3, .62):
        x = x0 + (x1 - x0) * k
        f.box("sash", x - .02, x + .02, y0, y1, -.1, -.06, (4,))
    f.box("sash", x0 + (x1 - x0) * .3, x0 + (x1 - x0) * .62, y1 - .33, y1 - .29, -.1, -.06, (4,))
for a in (172, 270, 292, 372, 392):
    f.box("sash:dark", X(a), X(a) + .025, Y(606), Y(60), 0, .012, (4,))
for py in (178, 230, 324, 375, 470, 517):
    f.box(D, X(172), X(394), Y(py) - .015, Y(py) + .015, 0, .012, (4,))
h.face(D, DEEP, Y(606), [shop, door])
h.parapet(B, H, D)
f.box(D, X(165), X(420), H, H + .5, -.9, -.35)
board(h, None, 163, 432, 622, 682, D, d=.08)
h.sign("CUSTOM", X(210), X(295), Y(643), Y(628), .08, A) if False else None
h.sign("CUSTOM TATTOOS", X(185), X(410), Y(651), Y(627), .08, A)
h.sign("LIFESTYLE", X(230), X(370), Y(677), Y(655), .08, A)
for a in (163, 424):
    f.box(D, X(a), min(X(a + 10), W), 0, Y(622), 0, .07)
h.shopwin(shop, D, 3, D)
h.door(door, D, "wood", .3, -.3, False, D)
f.box("stone", X(322), X(432), 0, .14, 0, .14)
f.box("stone", X(340), X(428), .14, .28, 0, .09)
f.railing("iron", X(150), X(315), 0, Y(800), .1, .2)
for c in (245, 328):
    for k in range(3):
        f.bump("wood", X(c + 8 * k - 8), Y(598) + .02, .13, .06, .12, 5)
inside(h, ("wood", "sash", A), .5, W - 1.4, -.9, 1)
f.box("lamp", X(245), X(295), Y(718), Y(712), -1.0, -.95)
h.save()
