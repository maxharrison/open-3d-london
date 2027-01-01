from block import *
B, S, IN = "brick", "stucco", "stucco:in"
h = Block("63", BASE | {B: (0x94503a, 0, .9), "brick:dark": (0x7a3a2a, 0, .9), S: (0xddd5bd, 0, .85), "sash:green": (0x1d5c45, 0, .7),
                        "wood": (0x58261e, 0, .7), IN: (0x8a5038, 0, .8), "gold": (0xe09a38, .2, .5)}, [(197, 575, 899, 372)], 13.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
G = "sash:green"
head = Y(744)
h.body(B, head, inner=IN, floor="wood")
wins = []
for a, b, ra, rb in ((417, 475, 0, 0), (527, 581, 0, 0), (628, 693, 0, 0)):
    wins += h.wins([(253, 290), (312, 334), (357, 393), (520, 550)], a, b)
h.face(B, head, H, wins)
h.glaze([w for k, w in enumerate(wins) if k % 4 != 1], B, 1, 2, None)
h.glaze(wins[1::4], B, 1, 1, None)
for a, b in ((417, 475), (527, 581), (628, 693)):
    for x0, x1 in ((253, 290), (312, 334), (357, 393), (520, 550)):
        f.box(S, X(x0 - 6), X(x1 + 6), Y(a), Y(a - 10), 0, .05, (4,))
    for px in (247, 399, 514, 555):
        f.box(S, X(px) - .09, X(px) + .09, Y(b), Y(a), 0, .02, (4,))
for py in (478, 586):
    h.band(S, py, .12, .08)
    for a, b in ((252, 293), (310, 340), (356, 401), (518, 562)):
        f.box("brick:dark", X(a), X(b), Y(py + 27), Y(py + 7), 0, .04, (4,))
f.cornice(S, 0, W, Y(395), H + .05, .25, ends=False)
h.band(S, 400, .2, .05)
# Dormers and the tall chimney.
for a, b in ((250, 290), (305, 336), (350, 392)):
    x0, x1 = X(a), X(b)
    f.box("slate", x0, x1, H, Y(325), -1.5, -.4, (0,))
    f.box(S, x0 - .08, x1 + .08, Y(325), Y(313), -1.5, -.32)
    h.f.relief("glass", s.box(x0 + .14, H + .2, x1 - .14, Y(328)), -.39, -.39, "none")
    f.box("sash", x0 + .12, x1 - .12, (H + Y(328)) / 2, (H + Y(328)) / 2 + .05, -.39, -.37, (4,))
f.box(B, X(400), X(470), H - .3, 15.9, -4.4, -3.5, (0,))
f.box("brick:dark", X(396), X(474), 15.9, 16.2, -4.45, -3.45)
f.box(B, X(197), X(222), H, H + 1.3, -1.2, -.5, (0,))
f.box("iron", X(298), X(298) + .05, Y(690), Y(400), .08, .13, (0, 1, 4))
f.box("sash", X(450), X(483), Y(678), Y(661), 0, .03)
# Shopfront.
d1 = s.box(X(222), .05, X(255), Y(790))
w1 = s.box(X(270), .65, X(332), Y(775))
d2 = s.box(X(348), .05, X(375), Y(775))
w2 = s.box(X(382), .6, X(560), Y(770))
h.face("wood", DEEP, head, [d1, w1, d2, w2], .02)
h.door(d1, "wood", "iron", .35, -.18, False, "wood")
h.shopwin(w1, "wood", 2, "wood")
h.door(d2, "wood", "wood", .3, -.2, True, "wood")
h.shopwin(w2, "wood", 4, "wood")
f.box("wood", 0, W, head, Y(700), 0, .08)
f.box("gold", 0, W, Y(700), Y(694), 0, .14)
for a, b, word in ((200, 342, "BISTRO 1"), (346, 575, "MEDITERRANEAN")):
    h.awning(G, X(a), min(X(b), W - .02), Y(712), Y(755), .8, .3)
    h.sign(word, X(a) + .25, min(X(b), W) - .25, Y(755) - .26, Y(755) - .05, .8, "sash", .18)
    c = (X(a) + min(X(b), W)) / 2
    k = lambda t: (Y(712) + (Y(755) - Y(712)) * t, .02 + .78 * t + .012)
    pts = [(c + .65 * np.cos(q), *k(.5 + .28 * np.sin(q))) for q in np.linspace(0, 2 * np.pi, 7)[:-1]]
    mid = f.at(c, *k(.5))
    p = [f.at(*q) for q in pts]
    tris = [[mid, p[j], p[(j + 1) % 6]] for j in range(6)]
    pass
for px in (270, 540):
    f.box("gold", X(px) - .08, X(px) + .08, Y(690), Y(676), .02, .14, (4,))
for px in (460,):
    f.box("wood", X(px) - .4, X(px) + .4, .7, .76, -1.2, -.6, (0,))
h.goods(1.0, W - 1.0, (1.7,), ("sash", "gold"), 5)
h.save()
