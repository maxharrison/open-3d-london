from block import *
S, BL, IN = "stucco", "sash:blue", "stucco:in"
h = Block("62", BASE | {S: (0xe2e2de, 0, .85), BL: (0x1d9ad8, 0, .6), "sash:navy": (0x223558, 0, .7), IN: (0x9c7050, 0, .8),
                        "wood": (0x7a5030, 0, .7), "lamp": (0xffc060, 0, .4)}, [(187, 440, 749, 195)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
N = "sash:navy"
head = Y(610)
h.body(S, head, inner=IN, floor="wood")
r1 = h.wins([(222, 257), (292, 325), (356, 389)], 262, 314)
r2 = h.wins([(224, 258), (294, 326), (360, 390)], 366, 436)
r3 = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(568), Y(487), True, 3) for a, b in ((226, 260), (295, 325), (361, 389))]
h.face(S, head, H, r1 + r2 + r3)
h.glaze(r1 + r2, S, 2, 2, None)
h.glaze(r3, S, 1, 2, None)
for w in r1 + r2:
    h.lintel(S, w, .12, .06, .1)
for w in r3:
    f.relief(S, w.buffer(.14, quad_segs=1).difference(w).intersection(s.box(0, w.bounds[1], W, 99)), 0, .06)
h.band(S, 320, .12, .09)
h.band(S, 440, .14, .1)
h.parapet(S, H, S)
d0 = s.box(X(190), .05, X(210), Y(630))
d1 = s.box(X(222), .05, X(256), Y(640))
win = s.box(X(264), .7, X(390), Y(640))
d2 = s.box(X(398), .05, X(432), Y(640))
h.face(N, DEEP, head, [d0, d1, win, d2], .02)
h.door(d0, N, N, .3, -.16, False, N)
h.door(d1, N, N, .3, -.4, True, N)
h.shopwin(win, N, 4, N)
h.door(d2, N, N, .3, -.18, True, N)
f.box(BL, X(206), W, head - .05, Y(576), 0, .1)
h.sign("PROSECCO", X(286), X(358), Y(595), Y(582), .1, "sash", .19)
h.sign("CAFFE", X(303), X(342), Y(608) - .02, Y(596) - .01, .1, "sash", .17)
h.awning(N, X(214), W - .02, Y(611), Y(638), .75, .3)
h.sign("ITALIAN FOOD - COFFEE", X(255), X(425), Y(638) - .25, Y(638) - .06, .75, "sash", .16)
for px in (270, 370):
    h.lamp(px, 572)
h.cafe(X(290), -.8)
h.goods(.6, W - .6, (1.7,), ("sash", "lamp", "wood"), 4)
h.lights(.5, W - .5, 2.4, -.9, 5)
h.save()
