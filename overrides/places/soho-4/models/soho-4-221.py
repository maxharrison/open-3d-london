from lib_h9 import *

B, P, Q, K = "brick", "stucco", "stucco:red", "stucco:black"
h = Block("221", mats({B: (0x4c3932, 0, .9), P: (0xdbd8d0, 0, .8), Q: (0xa8262a, 0, .6), K: (0x1b1c1e, 0, .6), "wood": (0x9a6c40, 0, .7)}), [(155, 470, 640, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.keep = (Q,)
head = Y(486)
h.body(B, head, inner=IN, floor="wood")
wins = h.wins([(226, 280), (349, 406)], 152, 236) + h.wins([(224, 278), (346, 405)], 314, 424)
h.face(B, Y(440), H, wins)
for w in wins:
    h.win(w, B, 1, 2, -.12, "stone")
    f.surround("sash", w, .07, 0, .03, False)
    x0, y0, x1, y1 = w.bounds
    f.box(B + "", x0 - .1, x1 + .1, y1 + .08, y1 + .36, 0, .02, (4,))
d0, d1, win = h.rect(196, 232, 525, 640), h.rect(388, 438, 522, 640), h.rect(257, 356, 501, 596)
vents = [h.rect(196, 232, 487, 512), h.rect(389, 437, 483, 512)]
h.face(P, DEEP, Y(440), [d0, d1, win] + vents)
for v in vents:
    f.reveal(P, v, -.08)
    f.relief(D, v, -.08, -.08, "none")
    x0, y0, x1, y1 = v.bounds
    for k in range(1, 4):
        f.box("sash", x0, x1, y0 + (y1 - y0) * k / 4 - .015, y0 + (y1 - y0) * k / 4 + .015, -.08, -.05, (4,))
h.door(d0, P, K, 0, -.2, True, K)
h.door(d1, P, K, .25, -.22, False, K)
h.win(win, P, 5, 3, -.15, None, K, False, "clear")
f.box(K, X(253), X(360), 0, Y(596), 0, .04)
f.box("wood", X(260), X(353), .42, .5, .04, .13)
for a in (262, 348):
    f.box("iron", X(a), X(a) + .05, 0, .42, .05, .12, (0, 1))
board(h, None, 250, 364, 453, 496, Q, d=.125)
h.sign("SOS STORIES", X(253), X(361), Y(473), Y(457), .125, "sash", .17)
h.sign("OF SAMOSAS", X(253), X(361), Y(492), Y(476), .125, "sash", .17)
f.cornice("stone", 0, W, Y(452), Y(436), .13, ends=False)
for a in (155, 238, 366, 452):
    f.box(P, X(a), min(X(a + 15), W), 0, Y(452), 0, .05)
    f.box("stone", X(a), min(X(a + 15), W), Y(480), Y(460), .05, .11)
h.parapet(B, H)
f.box(D, X(135) if False else 0, .45, Y(520), Y(482), .1, .14) if False else None
board(h, None, 157, 196, 482, 512, K, d=.14)
h.counter(X(265), X(330), "stone", "wood")
h.goods(X(260), X(355), (1.4, 1.85), ("sash", "wood", Q), 5)
for c in (285, 315, 350):
    f.lathe("lamp", X(c), -.6, [(.02, 2.0), (.12, 1.88), (.02, 1.75)], 6)
h.chimneys(B, H)
h.save()
