from util_h3 import *

B, S, D = "brick", "stone:frame", "sash:dark"
h = House("44", BASE | {B: (0x74603f, 0, .9), S: (0xa49a86, 0, .85), D: (0x141416, .1, .5), "red": (0xd0705a, 0, .5), "wood": (0x8a6a45, 0, .7),
                        "lamp": (0xffd890, 0, .4)}, (122, 415, 898, 12, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(12), Y(662)
h.shell(B, head, H)
rows = [(562, 656), (413, 502), (254, 346)]
wins = [h.rect(182, 358, y0, y1) for y0, y1 in rows] + [h.rect(177, 363, 90, 166)]
h.face(B, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, S, 4, 1, -.16, None)
    f.box("sash", x0, x1, y1 - .42, y1 - .36, -.16, -.12, (4,))
    for k in range(1, 8, 2):
        c = x0 + k * (x1 - x0) / 8
        f.box("sash", c - .012, c + .012, y1 - .4, y1 - .05, -.16, -.135, (0, 1, 4))
# The stone frame around the three floors, with the panels between them.
for a, b in ((165, 182), (358, 375)):
    f.box(S, X(a), X(b), head, Y(232), 0, .08)
    f.box(S, X(a), X(b), Y(150 if False else 172), Y(68), 0, .06) if False else None
f.box(S, X(165), X(375), Y(254), Y(232), 0, .1)
for y0, y1 in ((346, 413), (502, 562)):
    f.box(S, X(182), X(358), Y(y1), Y(y0), 0, .03, (4,))
    f.box(S, X(176), X(364), Y(y0 + 9), Y(y0), 0, .12)
for a, b in ((185, 222), (228, 318), (324, 355)):
    f.box(S, X(a), X(b), Y(397), Y(362), .03, .055, (4,))
f.box(S, X(202), X(338), Y(543), Y(517), .03, .065)
f.box(S, X(188), X(352), Y(528), Y(517), .065, .075, (4,))
# Top window frame and the ledge under it.
f.relief(S, s.box(X(155), Y(170), X(385), Y(55)).difference(wins[-1]), .04, .04, "none")
f.box(S, X(155), X(385), Y(68), Y(55), 0, .12)
f.box(S, X(122), X(415), Y(186), Y(170), 0, .3)
f.box(S, X(130), X(408), Y(196), Y(186), 0, .2)
for a in (150, 390):
    f.box(S, X(a) - .11, X(a) + .11, Y(222), Y(196), 0, .18)
    f.box(S, X(a) - .13, X(a) + .13, Y(256), Y(222), 0, .07)
f.box(S, 0, W, H - .12, H + .08, -.3, .14)
f.box("sash", X(372), X(388), Y(640), Y(622), 0, .1)
# Shop.
win = s.box(X(142), .75, X(228), 2.55)
door = s.box(X(236), .05, X(268), 2.55)
win2 = s.box(X(276), .75, X(330), 2.55)
flat = s.box(X(342), .05, X(385), 2.55)
h.face(D, DEEP, head, [win, door, win2, flat])
h.shopwin(win, D, 3, D)
h.shopwin(win2, D, 2, D)
for w in (win, win2):
    x0, _, x1, _ = w.bounds
    f.box("sash", x0 + .05, x1 - .05, 1.05, 1.55, -.2, -.18, (0, 1, 3, 4, 5))
h.door(door, D, D, .4, -.3, True, D)
h.door(flat, D, D, .4, -.3, False, D)
f.box(D, 0, W, 2.9, head, 0, .11)
h.sign("SUSHI KYU", X(182), X(305), Y(718), Y(692), .125, "red", .14)
h.goods(1.0, 4.2, (1.5, 2.0), ("wood", "sash", "iron", "lamp"), 6)
h.counter(1.0, 3.4, "wood", D)
for x in (1.3, 3.6):
    h.table(x, -.8)
h.lights(.8, 4.4, 2.4, -.8, 3)
h.chimneys(B, H)
h.save()
