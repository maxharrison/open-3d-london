from block import *

B, K, C, IN = "brick", "brick:dark", "stucco", "stucco:in"
D, Rd = "sash:dark", "sash:red"
h = Block("154", BASE | {B: (0x7c4936, 0, .9), K: (0x66382a, 0, .9), C: (0xcfcabb, 0, .85), IN: (0xa88058, 0, .8), D: (0x222224, 0, .5),
                         Rd: (0xa62c24, 0, .6), "wood": (0x8a5c34, 0, .7), "lamp": (0xffb850, 0, .4)},
          [(0, 1126, 1520, 0), (150, 368, 895, 280)])
H = h.H
head = h.use(1).Y(690)
h.body(B, head, inner=IN, floor="wood")
# St Anne's Court has no photo: a plain wall with the cornices carried round.
h.use(0)
f, W = h.f, h.W
h.face(B, DEEP, H, [])
f.box(C, 0, W, head - .1, head + .14, 0, .12, (4,))
f.box("stone", 0, W, H - .45, H - .25, 0, .13, (4,))
h.parapet(B, H, D)
# The narrow tower on Wardour Street.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((335, 398), (474, 541), (605, 679)) for a, b in ((204, 234), (254, 288))]
h.face(B, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 4, -.14, "stone")
for y0, y1 in ((335, 398), (474, 541), (605, 679)):
    f.box("stone", X(196), X(296), Y(y0), Y(y0) + .24, 0, .08, (4,))
for py in (428, 566):
    f.box(K, X(200), X(292), Y(py + 14), Y(py - 10), 0, .04, (4,))
    for k in range(6):
        f.box(B, X(204 + k * 15), X(214 + k * 15), Y(py + 9), Y(py - 5), .04, .06, (4,))
for a, b in ((0, .52), (W - .52, W)):
    f.box(B, a, b, head, Y(308), 0, .1, (0, 4))
    for py in (352, 428, 500, 566, 640):
        f.box(K, a, b, Y(py), Y(py) + .14, .1, .13, (4,))
f.box("stone", 0, W, Y(308), Y(296), 0, .12)
f.cornice(K, 0, W, Y(296), H - .02, .15, ends=False)
h.parapet(B, H, D)
# The cream bakery front.
win = s.box(X(180), Y(848), X(312), Y(768))
h.face(C, DEEP, head, [win], .03)
h.shopwin(win, C, 3, D)
for a, b in ((180, 220), (226, 266), (272, 312)):
    p = s.box(X(a), Y(882), X(b), Y(858))
    f.relief(C, p.difference(p.buffer(-.05, join_style="mitre")), .06, .06, "none")
for a, b in ((0, .36), (W - .36, W)):
    f.box(C, a, b, 0, Y(734), .03, .1, (0, 4))
f.box(C, 0, W, head - .1, head + .14, 0, .14, (4,))
h.sign("GAIL'S", X(190), X(282), Y(732), Y(707), .05, Rd, .14)
h.awning(Rd, .03, W - .03, Y(748), Y(766), .8, .16)
h.goods(1.0, W - 1.0, (1.4, 1.9), ("wood", "sash", "stone"), 5)
h.counter(1.0, W - .9, "stone", "wood", -1.5)
h.lights(.7, W - .7, 2.4, -.8, 3)
h.save()
