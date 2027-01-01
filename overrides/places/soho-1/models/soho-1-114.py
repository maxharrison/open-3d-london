from h6_h6 import *
B, P, D, G = "brick", "stucco", "sash:dark", "sash:green"
h = start("114", {B: (0x3b302b, 0, .9), P: (0xcfc6b2, 0, .85), D: (0x17181a, 0, .5), G: (0x1f5a38, 0, .6),
                  "stucco:in": (0xe0b070, 0, .8), "sash:pink": (0xd0607a, 0, .6)}, (348, 578, 750, 372), 13.3)
H = h.H
h.keep = ("sash:green",)
head = body(h, B, 650)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
for a, b, y0, y1 in ((372, 410, 398, 442), (375, 416, 470, 525), (378, 420, 558, 620)):
    ws += windows(h, B, [(a, b)], [(y0, y1)], 3, 4, "stone", "brick")
ws += windows(h, B, [(349, 362)], [(564, 590)], 1, 2)
h.face(B, head, H, ws)
h.parapet(B, H)
w1 = shop(h, 384, 425, 715, 657, P, 2, G)
d1 = door(h, 434, 453, 660, P, P)
w2 = shop(h, 473, 562, 728, 662, D, 4, D)
d2 = door(h, 564, 576, 660, D, D, glazed=True)
h.face(P, DEEP, head, [w1, d1, s.box(X(458), DEEP, W, head)])
h.face(D, DEEP, head, [w2, d2, s.box(0, DEEP, X(458), head)])
f.box(G, X(382), X(428), 0, Y(716), 0, .05)
board(h, 458, 578, 625, 651, D, "BEN & JERRY'S", "sash", .03, (464, 572), .14)
f.box(D, X(458), W, Y(625), Y(618), 0, .18)
for a in (358, 445):
    f.box("iron", X(a), X(a) + .09, Y(745), H - .4, 0, .09, (0, 4))
f.box("sash", X(515), X(553), Y(600), Y(586), 0, .03)
store(h, 384, 425, ("sash", "wood", "sash:pink"), 4)
h.counter(X(478), X(555))
h.goods(X(475), X(560), (1.5, 2.0), ("sash", "wood", "sash:pink"), 7)
h.lights(X(475), X(560), 2.3, -.8, 3)
h.cafe(X(505), -.75)
h.save()
