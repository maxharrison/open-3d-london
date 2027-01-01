from block import *

B, P, K = "brick", "stucco", "sash:black"
h = Block("56", BASE | {B: (0x5c4a3e, 0, .9), P: (0xdad6c8, 0, .85), K: (0x24272a, 0, .6), "brick:red": (0x74402f, 0, .9),
                        "wood": (0x5a3c28, 0, .7), "green": (0x2c5a34, 0, .7), "red": (0xa8302a, 0, .6)},
          [(155, 410, 750, 170)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.0
h.body(B, head, floor="wood", cap=0)
h.prism("slate", h.slab(2.4, 8), H - .35, 13.6)
wins = [h.rect(a, b, *r) for r, xs in (((230, 281), ((196, 239), (273, 316), (352, 394))), ((331, 404), ((193, 238), (271, 316), (348, 394))),
                                       ((458, 534), ((192, 235), (267, 312), (343, 389)))) for a, b in xs]
h.face(B, Y(550), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, P, 3, 4, -.12, P)
    f.relief("brick:red", s.box(x0 - .1, y1, x1 + .1, y1 + .27), .015, .015, "none")
h.band(P, 285, .12, .06)
h.band(P, 408, .14, .06)
h.parapet(B, H, K)
d1, win, d2 = h.rect(172, 217, 615, 746), h.rect(224, 322, 616, 706), h.rect(345, 388, 615, 746)
h.face(P, DEEP, Y(550), [d1, win, d2], .02)
h.door(d1, P, "sash", .25, -.22, True, "sash")
h.door(d2, P, "sash", .25, -.22, False, "sash")
h.shopwin(win, P, 3, "wood")
f.box("sash", X(157), X(404), Y(583), Y(550), .02, .11, (4,))
f.box(K, X(157), X(404), Y(550), Y(538), 0, .14, (4,))
h.sign("SUSHI", X(232), X(325), Y(580), Y(557), .125, "green", .2)
h.sign("EATERY", X(330), X(392), Y(576), Y(563), .125, K, .16)
h.awning(P, .03, W - .03, Y(586), Y(602), .8, .25, "slate", 22)
f.box("iron", X(178), X(190), Y(505), Y(492), 0, .05)
f.box("red", X(240), X(253), Y(523), Y(513), 0, .04)
for a in (243, 300, 355):
    f.box("wood", X(a), X(a + 25), .65, .71, .01, .14)
    f.box("iron", X(a + 11), X(a + 14), 0, .65, .06, .09, (0, 1))
for c in (X(255), X(300)):
    h.cafe(c, -.9)
h.counter(1.0, W - 1.0, "wood", K, -2.0)
h.goods(1.0, W - 1.0, (1.7, 2.2), ("sash", "green", "red", "wood"), 6)
h.lights(.5, W - .5, 2.5, -.8, 3, "sash")
h.save()
