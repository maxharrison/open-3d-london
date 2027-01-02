from row_h6 import *

h = house("118", (132, 478, 800, 38), 13.7, {"gold": (0xe09a30, .2, .5)})
f, X, Y, W = h.f, h.X, h.Y, h.W
flat = s.box(X(145), .05, X(207), Y(612))
win = s.box(X(221), Y(742), X(369), Y(608))
door = s.box(X(378), .05, X(448), Y(612))
ws = upper(h, [(170, 220), (266, 318), (368, 418)], [(450, 553), (285, 375), (122, 210)], [flat, win, door], 590)
for py in (408, 244):
    for a, b in ((165, 228), (258, 326), (360, 428)):
        f.box("brick:arch", X(a), X(b), Y(py + 5), Y(py - 5), 0, .04, (4,))
h.door(flat, B, DARK, .55)
h.door(door, B, DARK, .55, -.2, True)
h.win(win, B, 1, 1, -.15, None, DARK, False, "clear")
f.box(DARK, 0, W, Y(608), Y(562), 0, .07)
f.box(DARK, 0, W, Y(565), Y(556), 0, .12)
for a, b in ((132, 145), (207, 221), (369, 378), (448, 478)):
    f.box(DARK, X(a), X(b), 0, Y(608), 0, .05)
f.box(DARK, X(221), X(369), 0, Y(742), 0, .05)
f.box(DARK, X(230), X(320), Y(704), Y(681), -.43, -.4)
House.sign(h, "ART4NOISE", X(234), X(316), Y(699), Y(686), -.395, "gold", .14)
f.beam("sash", (X(385), Y(592)), (X(430), Y(575)), .04, .04, .1)
f.box("lamp", X(442), X(459), Y(598), Y(575), 0, .1)
f.box("iron", X(136), X(141), Y(560), h.H - .3, 0, .08)
h.goods(.9, 4.4, (1.1, 1.7), ("wood", DARK, "sash"), 6)
h.counter(2.0, 3.6, d=-1.6)
h.lights(.6, W - .6, Y(590) - .15)
h.save()
