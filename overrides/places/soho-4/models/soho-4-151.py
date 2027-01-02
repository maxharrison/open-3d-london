from block import *

C, T, K, R = "stucco", "stucco:white", "wood", "red"
h = Block("151", BASE | {C: (0x7b7b73, 0, .9), T: (0xe4e1d8, 0, .8), K: (0x1c1d20, 0, .5), R: (0xc23a2c, 0, .6),
                         "green": (0x3f6633, 0, .8), "lamp": (0xffd48a, 0, .4)}, [(130, 392, 699, 155)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(500)
h.body(C, head)
up = h.wins([(170, 203), (246, 287), (326, 361)], 250, 326)
low = h.wins([(176, 204), (247, 287), (325, 362)], 389, 490)
h.face(C, head, H, up + low)
h.glaze(up + low, C, 2, 2, None, d=-.2)
for w in up + low:
    x0, y0, x1, y1 = w.bounds
    f.relief(T, s.box(x0 - .25, y0 - .02, x1 + .25, y1 + .26).difference(w), 0, .06)
    f.box("stone", x0 - .3, x1 + .3, y0 - .12, y0 - .02, 0, .12, (4,))
for w in up:
    x0, y0, x1, _ = w.bounds
    f.box("iron", x0 - .15, x1 + .15, y0, y0 + .22, -.06, .13)
    for k in range(4):
        f.bump("green", x0 - .1 + (k + .5) * (x1 - x0 + .2) / 4, y0 + .27, .17, .06, .09, 5)
f.box(C, 0, W, Y(190), Y(178), 0, .08, (4,))
f.cornice("stone", 0, W, Y(186), Y(163), .3, ends=False)
h.parapet(C, H)
h.chimneys(C, H)
f.box(T, .02, .16, head, Y(186), 0, .06, (4,))
# Hedge over the black shop front.
f.box("iron", 0, W, head - .05, head + .16, 0, .14)
for k in range(11):
    f.bump("green", (k + .5) * W / 11, head + .28 + .08 * (k % 3), .28, .06, .13, 5)
w1 = s.box(X(142), Y(660), X(262), Y(562))
door = s.box(X(282), .04, X(332), Y(565))
w2 = s.box(X(342), Y(660), X(384), Y(562))
h.face(K, DEEP, head, [w1, door, w2])
h.win(w1, K, 3, 1, -.15, None, K, False, "clear")
h.win(w2, K, 1, 1, -.15, None, K, False, "clear")
h.door(door, K, K, .0, -.3, True, K)
for a, b in ((130, 140), (268, 278), (336, 340), (386, 392)):
    f.box(K, X(a), X(b), 0, Y(545), 0, .07, (4,))
f.box(K, 0, W, Y(545), head - .05, 0, .07)
f.box("iron", X(140), X(264), Y(670), Y(661), 0, .1)
h.sign("FELLA", X(175), X(235), Y(592), Y(570), -.13, R, .18)
f.box("sash", X(157), X(192), Y(636), Y(620), -.15, -.12)
f.bump("stone", X(327), Y(528), .12, .07, .08, 6)
h.goods(.5, 3.2, (1.5, 2.0), (R, "stone", "green", "sash"), 7)
h.counter(.5, 2.6, K, K)
h.cafe(1.3, -.9)
h.cafe(3.0, -1.1)
h.lights(.5, 4.6, head - .5)
h.save()
