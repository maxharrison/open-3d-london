from row_h6 import *

h = house("119", (113, 360, 738, 60), 12.65, {"gold": (0xc9b57a, .3, .4), "red": (0xa8342c, 0, .6)})
f, X, Y, W = h.f, h.X, h.Y, h.W
w1 = s.box(X(128), Y(690), X(164), Y(570))
door = s.box(X(171), .05, X(240), Y(568))
w2 = s.box(X(246), Y(690), X(292), Y(570))
d2 = s.box(X(300), .05, X(345), Y(572))
upper(h, [(163, 211), (260, 310)], [(412, 507), (262, 355), (135, 213)], [w1, door, w2, d2], 560)
h.win(w1, B, 2, 3, -.15, None, DARK, False, "clear")
h.win(w2, B, 2, 3, -.15, None, DARK, False, "clear")
h.door(door, B, DARK, .45, -.25, True, DARK)
h.door(d2, B, DARK, .45, -.2, False, DARK)
f.box(DARK, 0, W, Y(568), Y(532), 0, .07)
f.box(DARK, 0, W, Y(533), Y(523), 0, .13)
for a, b in ((113, 127), (349, 360)):
    f.box(DARK, X(a), X(b), 0, Y(568), 0, .06)
for a, b in ((128, 164), (246, 292)):
    f.box(DARK, X(a), X(b), 0, Y(690), 0, .04)
House.sign(h, "FLYERS LONDON", X(140), X(326), Y(563), Y(545), .075, "gold", .15)
# Barber's pole in the doorway.
for k in range(6):
    f.box("red" if k % 2 else "sash", X(160), X(167), Y(612) + k * .11 - .4, Y(612) + k * .11 - .29, .02, .1, (4,))
h.goods(.5, 4.7, (1.1, 1.7), ("wood", "sash", "red"), 7)
h.cafe(1.6, -1.3)
h.cafe(3.6, -1.3)
h.lights(.4, W - .4, Y(560) - .15)
h.save()
