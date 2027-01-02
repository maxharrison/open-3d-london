from block import *

C, T, K = "stucco", "stucco:pale", "wood"
h = Block("156", BASE | {C: (0xe3d9bf, 0, .85), T: (0xe8e2d0, 0, .85), K: (0x3a3d3c, 0, .6), "green": (0x3f6633, 0, .8),
                         "lamp": (0xe8a860, 0, .6)}, [(142, 462, 899, 150)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(688)
attic = Y(238)
h.body(C, head)
r3 = h.wins([(217, 268), (325, 380)], 270, 324)
r2 = h.wins([(222, 269), (325, 375)], 432, 506)
r1 = h.wins([(222, 272), (323, 375)], 565, 650)
h.face(C, head, attic, r3 + r2 + r1)
h.glaze(r3 + r2 + r1, C, 2, 3, "stone", d=-.2)
for w in r3 + r2 + r1:
    f.surround(C, w, .11, 0, .05, False)
# The mansard with two dormers.
f.m.hexa("slate", [f.at(0, attic, -.05), f.at(W, attic, -.05), f.at(W, attic, -1.2), f.at(0, attic, -1.2),
                   f.at(.1, H, -.5), f.at(W - .1, H, -.5), f.at(W - .1, H, -1.2), f.at(.1, H, -1.2)], (0,))
for a, b in ((226, 279), (323, 378)):
    f.box(C, X(a), X(b), attic, Y(188), -.9, -.1)
    f.window(s.box(X(a) + .1, Y(224), X(b) - .1, Y(194)), -.085, 2, 1, .03, .06)
    f.box("stone", X(a) - .06, X(b) + .06, Y(188), Y(182), -.9, -.04)
for a in (.1, W - .1):
    f.box(C, a - .1, a + .1, attic, H + .1, -.9, -.1)
h.chimneys(C, H)
f.cornice("stone", 0, W, Y(248), Y(232), .18, ends=False)
# The great cornice on brackets.
f.box(C, 0, W, Y(364), Y(345), 0, .1, (4,))
f.cornice(C, 0, W, Y(348), Y(322), .55, ends=True)
for a in (172, 190, 290, 306, 408, 428):
    f.box(C, X(a) - .07, X(a) + .07, Y(385), Y(345), 0, .26, (4,))
    f.box(C, X(a) - .05, X(a) + .05, Y(402), Y(385), 0, .12, (4,))
f.row("stone", 0, W, .3, .14, Y(372), Y(364), 0, .08)
# Two fluted pilasters.
for a, b in ((163, 192), (402, 431)):
    f.box(C, X(a), X(b), Y(660), Y(420), 0, .07, (4,))
    for k in range(3):
        q = X(a) + (k + 1) * (X(b) - X(a)) / 4
        f.box(T, q - .025, q + .025, Y(648), Y(430), .07, .1, (4,))
    f.box("stone", X(a) - .06, X(b) + .06, Y(420), Y(404), 0, .13, (4,))
    f.bump("iron", (X(a) + X(b)) / 2, Y(664), .14, .1, .1, 5)
for a, b in ((217, 277), (318, 380)):
    f.box("stone", X(a), X(b), Y(520), Y(508), 0, .12, (4,))
for a, b in ((218, 272), (322, 376)):
    f.box("iron", X(a), X(b), Y(675), Y(660), .02, .14)
    for k in range(4):
        f.bump("green", X(a) + (k + .5) * (X(b) - X(a)) / 4, Y(654) + .05 * (k % 2), .2, .08, .1, 5)
# Ground floor: the dark shop on the left and the pale front on the right.
door = s.box(X(168), .04, X(200), Y(738))
hatch = s.box(X(214), Y(830), X(284), Y(752))
win = s.box(X(309), Y(868), X(356), Y(741))
d2 = s.box(X(378), .04, X(424), Y(741))
left = s.box(0, DEEP, X(302), head)
h.face(K, DEEP, head, [door, hatch, s.box(X(302), DEEP, W, head)])
h.face(T, DEEP, head, [win, d2, left])
h.door(door, K, "lamp", .3, -.35, False, K)
h.win(hatch, K, 2, 1, -.18, None, "sash", False, "clear")
h.win(win, T, 1, 1, -.18, None, "iron", False, "clear")
f.railing("iron", X(309), X(356), Y(868), Y(790), -.05, .1)
h.door(d2, T, T, .0, -.25, True, T)
for a, b in ((292, 302), (365, 372), (434, 462)):
    f.box(T, X(a), X(b), 0, Y(705), 0, .06, (4,))
f.box("stone", 0, W, head - .03, head + .1, 0, .14)
h.sign("1", X(148), X(158), Y(712), Y(712) + .32, .01, "sash", .18)
h.awning("sash", X(190), X(280), Y(728), Y(752), .7, .16)
f.box("iron", X(284), X(298), Y(860), Y(775), 0, .1)
h.goods(1.9, 2.9, (1.4, 1.9), ("sash", "lamp", "stone"), 4)
h.counter(1.7, 3.0, "stone", "sash")
h.cafe(5.2, -1.2)
h.lights(1.0, 6.0, head - .4)
h.save()
