from util_h1 import *

B, R, K = "brick", "brick:red", "sash:dark"
h = Block("23", BASE | {B: (0x6e604a, 0, .9), R: (0x86503a, 0, .9), K: (0x34383a, 0, .6), "in": (0x8a6444, 0, .8), "wood": (0x5c3c26, 0, .7),
                        "gold": (0xc8ae78, .3, .4), "lamp": (0xffc060, 0, .4), "red": (0x8c2c28, 0, .6)}, [(133, 462, 650, 122)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(545)
h.body(B, head, floor="wood")
ups = h.wins([(209, 270), (333, 397)], 176, 268) + h.wins([(208, 269), (333, 396)], 349, 457)
h.face(B, head, H, ups)
for w in ups:
    h.win(w, B, 1, 2, -.14, "stone")
    x0, _, x1, y1 = w.bounds
    f.box(R, x0 - .1, x1 + .1, y1, y1 + .3, 0, .025, (4,))
h.parapet(B, H)
f.box("sash", X(144), X(188), Y(420), Y(394), 0, .03)
f.box("iron", X(292), X(314), Y(422), Y(384), 0, .03)
f.box(K, 0, W, Y(520), Y(467), 0, .07)
h.sign("MY PLACE", X(205), X(345), Y(506), Y(483), .08, "gold", .16)
door = s.box(X(155), .05, X(203), Y(550))
w1 = s.box(X(213), Y(625), X(280), Y(550))
d2 = s.box(X(291), .05, X(345), Y(550))
w2 = s.box(X(354), Y(625), X(455), Y(550))
h.face(K, DEEP, head, [door, w1, d2, w2], .02)
h.door(door, K, K, 0, -.18, False, K)
h.door(d2, K, K, .35, -.3, True, K)
h.shopwin(w1, K, 2, K)
h.shopwin(w2, K, 2, K)
h.awning(K, X(137), X(452), Y(520), Y(537), .5, .2)
f.box("sash", X(137), X(452), Y(526), Y(520), .02, .06)
h.sign("MY PLACE SOHO", X(195), X(395), Y(560), Y(537), .52, "sash", .13)
h.goods(1.2, 4.6, (1.5, 1.95), ("sash", "gold", "red", "wood"), 7)
h.counter(2.6, 4.4, "wood", K)
h.cafe(1.6, -1.0)
h.lights(.6, 4.4, 2.1, -.8, 3)
h.save()
