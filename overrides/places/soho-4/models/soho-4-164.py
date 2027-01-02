from block import *

C, K, G, A = "stucco", "wood", "green", "canvas"
h = Block("164", BASE | {C: (0xe2e0d8, 0, .85), K: (0x232426, 0, .55), G: (0x3d6030, 0, .8), A: (0xbfb7a4, 0, .8),
                         "gold": (0xd9a04a, .3, .4), "lamp": (0xffd48a, 0, .4)}, [(170, 668, 899, 140)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(664)
roof = Y(180)
h.body(C, head)
top = [h.rect(222, 279, 282, 345), h.rect(311, 505, 265, 340), h.rect(533, 608, 240, 305)]
mid = [h.rect(219, 278, 428, 498), h.rect(309, 504, 418, 494), h.rect(535, 608, 397, 472)]
low = [h.rect(219, 277, 580, 640), h.rect(307, 504, 571, 638), h.rect(534, 608, 560, 630)]
h.face(C, head, roof, top + mid + low)
for row in (top, mid, low):
    for w, n in zip(row, (2, 7 if row is not top else 5, 2)):
        h.win(w, C, n, 1 if row is top else 3, -.17, None, "sash", False)
        x0, y0, x1, y1 = w.bounds
        f.box("stone", x0 - .18, x1 + .18, y0 - .2, y0, 0, .14, (4,))
        f.box(C, x0 - .12, x1 + .12, y0 - .3, y0 - .2, 0, .07, (4,))
        if row is not top:
            f.box("sash", x0, x1, y0 + (y1 - y0) * .6, y0 + (y1 - y0) * .67, -.17, -.12)
for w in (mid[0], low[0], low[2], mid[2], low[1]):
    x0, _, x1, y1 = w.bounds
    f.box("stone", x0 - .18, x1 + .18, y1 + .12, y1 + .24, 0, .12, (4,))
f.relief("stone", s.Polygon([(X(395), Y(535)), (X(410), Y(520)), (X(395), Y(505)), (X(380), Y(520))]), 0, .04)
for a, b in ((180, 188), (295, 303), (515, 522), (655, 662)):
    f.box(C, X(a), X(b), head, roof, 0, .05, (4,))
f.cornice("stone", 0, W, Y(192), Y(176), .22, ends=False)
h.parapet(C, roof)
# The two roof boxes and the chimneys.
for a, b, y in ((240, 380, 150), (462, 585, 122)):
    f.box("slate", X(a), X(b), roof - .35, Y(y), -2.6, -.7, (0,))
    f.box("stone", X(a) - .08, X(b) + .08, Y(y), Y(y) + .1, -2.7, -.6)
h.chimneys(C, roof)
# The long hedge.
f.box("iron", 0, W, head, head + .2, 0, .14)
for k in range(20):
    f.bump(G, (k + .5) * W / 20, head + .3 + .14 * ((k * 7) % 3) / 2, .4, .05, .16, 5)
# Ground floor.
w1 = s.box(X(196), Y(850), X(282), Y(770))
w2 = s.box(X(300), Y(860), X(420), Y(755))
d1 = s.box(X(430), .04, X(494), Y(750))
w3 = s.box(X(500), Y(860), X(530), Y(755))
d2 = s.box(X(556), .04, X(622), Y(745))
h.face(C, DEEP, head, [s.box(X(188), DEEP, W - .05, Y(685)), s.box(X(287), DEEP, W - .05, head)])
h.face(K, DEEP, head, [w1, w2, d1, w3, d2, s.box(0, DEEP, X(188), head), s.box(X(188), Y(685), X(287), head)], -.004)
for w, n in ((w1, 2), (w2, 3), (w3, 1)):
    h.win(w, K, n, 1, -.17, None, "iron", False, "clear")
h.door(d1, K, K, .35, -.35, True, "iron")
h.door(d2, K, K, .35, -.35, True, "iron")
f.box(C, X(172), X(188), 0, head, 0, .08, (4,))
f.box(K, X(288), X(656), Y(735), head, 0, .08)
h.sign("THE COUNTER", X(367), X(545), Y(719), Y(696), .07, "gold", .18)
f.box("sash", X(636), X(650), Y(718), Y(698), .08, .11)
h.awning(A, X(170), X(510), Y(735), Y(760), 1.2, .28)
h.pots(X(562), X(650), 0, 1, -.02, G, "iron") if False else None
h.goods(3.2, 7.0, (1.4, 1.9), ("stone", "lamp", "gold", "sash"), 10)
h.counter(3.6, 6.6, "stone", K)
for x in (2.5, 6.0):
    h.cafe(x, -.9)
h.lights(1.0, 10.0, head - .45, -1.0, 6)
h.save()
