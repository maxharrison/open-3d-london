from common_low2 import *

C, P, IN = "brick", "stucco:pink", "stucco:in"
IN = "sash"
h = House("02", BASE | {C: (0x86c4d6, 0, .85), P: (0xc9827a, 0, .75), "wood": (0x6e4a32, 0, .7),
                        "sash:blue": (0x3f7c8c, 0, .6), "red": (0xd8303c, 0, .5), "orange": (0xe0662c, 0, .7)}, (125, 598, 601, 72, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head, bh = Y(74), Y(430), Y(430)
h.shell(C, head, H, inner=IN, floor="wood")
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((170, 241), (298, 376)) for a, b in ((182, 227), (280, 327), (382, 431), (487, 533))]
h.face(C, head, H, wins)
for w in wins:
    h.win(w, C, 1, 2, sill="sash:blue")
    x0, _, x1, y1 = w.bounds
    f.box("sash:blue", x0 - .06, x1 + .06, y1, y1 + .16, 0, .04)
h.parapet(C, H, "slate")
# Pink shop front with its cornice and board.
win1 = s.box(X(207), Y(515), X(306), Y(442))
win2 = s.box(X(401), Y(515), X(507), Y(442))
door = s.box(X(329), .03, X(373), Y(465))
side = s.box(X(515), Y(545), X(578), Y(455))
h.face(P, DEEP, bh, [win1, win2, door, side])
h.win(win1, P, 3, 1, -.16, None, P, False, "clear")
h.win(win2, P, 3, 1, -.16, None, P, False, "clear")
h.win(side, P, 2, 1, -.14, None, P, False, "glass")
h.door(door, P, P, .4, -.22, True, P)
f.box(P, 0, W, Y(383) - .12, Y(383), 0, .15)
f.box(P, 0, W, Y(433), Y(433) + .08, 0, .1)
for x in (X(127), X(592)):
    f.box(P, x, x + .22, Y(430), Y(385), 0, .14)
for a, b in ((140, 196), (210, 303), (404, 505), (520, 574)):
    p = h.rect(a, b, 532, 568)
    f.relief(P, p.difference(p.buffer(-.05, join_style="mitre")), 0, .035)
for x in (X(128), X(198), X(316), X(385), X(510), X(584)):
    f.box(P, x, x + .14, 0, Y(430), 0, .06)
for x0, x1 in ((X(207), X(306)), (X(401), X(507))):
    f.box("wood", x0 - .05, x1 + .05, Y(520), Y(515), -.05, .15)
h.sign("Simmons", X(310), X(400), Y(424), Y(403), .02, "red", .14)
h.awning("orange", X(527), X(600) + .05, Y(432), Y(470), .8, .2, "sash", 8)
f.box(P, 0, W, head, Y(383) - .1, -.05, .006, (0, 1, 3, 4, 5))
# Hanging neon sign.
f.box("iron", X(353), X(357), Y(380), Y(228), .06, .1)
f.box("iron", X(330), X(380), Y(232), Y(228), .02, .1)
f.box("red", X(347), X(362), Y(355), Y(265), .02, .14)
f.box("iron", X(126), X(133), 0, H, .02, .1, (4,))
# Bar inside.
f.box("wood", X(220), X(500), .04, 1.05, -1.9, -1.45, (0,))
h.goods(1.5, W - 1.5, (1.5, 2.0), ("sash", "red", "wood"), 12)
for c in (1.8, W - 1.9):
    h.table(c, -.9)
h.save()
