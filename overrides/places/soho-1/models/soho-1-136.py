from h6_h6 import *
B, D, G = "brick", "sash:dark", "sash:grey"
h = start("136", {B: (0x6e3b2e, 0, .9), D: (0x17181a, 0, .5), G: (0x8d9298, 0, .6), "sash:red": (0xa03028, 0, .6)}, (180, 398, 862, 258), 15.0)
H = h.H
head = body(h, B, 732)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
for y0, y1, xs in ((292, 380, [(203, 254), (307, 366)]), (406, 490, [(199, 250), (304, 363)]), (522, 596, [(197, 247), (300, 358)]), (637, 702, [(194, 245), (296, 354)])):
    ws += [h.rect(p, q, y0, y1) for p, q in xs]
h.face(B, head, H, ws)
for i, w in enumerate(ws):
    h.win(w, B, 3 if i > 5 else 2, 2 if i > 5 else 1, sill=G, wood="sash")
    x0, y0, x1, y1 = w.bounds
    h.f.surround(G, w, .09, 0, .04, False)
for c, y0, y1 in ((0, 300, 384), (1, 400, 466)):
    p, q = ((226, 250), (320, 352))[c]
    f.m.hexa("glass", [f.at(X(a), Y(y), d) for y, pts in ((y1, ((p, 0), (q, .1), (q, .13), (p, .03))), (y0, ((p, 0), (q, .1), (q, .13), (p, .03)))) for a, d in pts])
h.parapet(B, H)
w1 = shop(h, 192, 300, 848, 762, D, 4, D)
d1 = door(h, 328, 362, 760, D, G)
h.face(D, DEEP, head, [w1, d1])
board(h, 180, 384, 735, 757, D, "KISSATEN", "sash", .01, (188, 318))
f.box("sash:red", X(262), X(300), Y(785), Y(772), -.15, -.12)
f.box("iron", X(181), X(187), .1, H - 1, 0, .11)
cafe(h, 192, 300)
h.counter(X(240), X(298))
h.chimneys(B, H)
h.save()
