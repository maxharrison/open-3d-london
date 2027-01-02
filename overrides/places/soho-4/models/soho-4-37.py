from block import *

B, R, K, IN = "brick", "brick:red", "sash:black", "stucco:in"
h = Block("37", BASE | {B: (0x7a6753, 0, .9), R: (0x94503c, 0, .9), K: (0x16171a, .1, .5), IN: (0xe6dfcc, 0, .8),
                        "wood": (0x8a6a48, 0, .7), "lamp": (0xffd488, 0, .4)}, [(178, 667, 745, 103)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(555)
h.body(B, head, inner=IN, floor="wood")
cols = [(258, 325), (453, 510), (559, 617)]
top, mid, low = h.wins(cols, 165, 236), h.wins(cols, 296, 382), h.wins(cols, 441, 541)
h.face(B, head, H, top + mid + low)
for row in (top, mid, low):
    h.glaze(row, B, 2, 2)
    for w in row:
        x0, _, x1, y1 = w.bounds
        f.relief(R, s.Polygon([(x0 - .05, y1), (x1 + .05, y1), (x1 + .15, y1 + .3), (x0 - .15, y1 + .3)]), .008, .008, "none")
h.parapet(B, H, "slate")
# Railing on the roof
f.railing("sash", X(250), X(525), H + .05, H + .75, -.5, .5)
door = s.box(X(198), .05, X(238), Y(602))
w1 = s.box(X(257), Y(700), X(385), Y(600))
w2 = s.box(X(424), Y(703), X(612), Y(594))
corner = s.box(X(622), .05, X(648), Y(600))
h.face(K, DEEP, head, [door, w1, w2, corner], .02)
f.box(K, 0, W, Y(587), Y(560), .02, .08, (4,))
f.cornice(K, 0, W, Y(560), head + .1, .14, ends=False)
h.sign("AESOP", X(612), X(664), Y(582), Y(568), .095, "sash", .12)
for a, b in ((178, 196), (240, 254), (398, 420), (650, 667)):
    f.box(K, X(a), min(X(b), W), 0, Y(587), .02, .1, (0, 4))
h.door(door, K, K, .45, -.25, False, K)
h.door(corner, K, K, .4, -.3, True, K)
for w, n in ((w1, 3), (w2, 4)):
    h.win(w, K, n, 1, -.16, None, K, False, "clear")
    x0, y0, x1, y1 = w.bounds
    for k in range(n):
        a, b = x0 + k * (x1 - x0) / n, x0 + (k + 1) * (x1 - x0) / n
        m = (a + b) / 2
        f.relief(K, s.box(a, y1 - .14, b, y1).difference(s.Polygon([(a, y1 - .14), (a + .12, y1 - .05), (m, y1 - .02), (b - .12, y1 - .05), (b, y1 - .14)])), -.13, -.13, "none")
    f.box(K, x0 - .05, x1 + .05, y0 - .1, y0, -.05, .09, (4,))
    f.box(K, x0 + .15, x1 - .15, .12, y0 - .18, .02, .05, (0, 4))
# Blade sign, small
f.box("iron", X(222), X(224), Y(575), Y(570), 0, .14)
f.box("sash", X(226), X(250), Y(578), Y(563), .08, .13)
h.goods(1.8, W - .5, (.9, 1.5, 2.0), ("wood", "sash", "wood"), 11, size=.22)
h.counter(X(440), X(575), "stone", "sash", -1.5)
h.lights(1.8, W - .5, head - .3, -1.0, 4)
h.chimneys(B, H)
h.save()
