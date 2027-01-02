from green_h6 import *

M = "sash:maroon"
h = house("110", (68, 432, 815, 85), {M: (0x5a2124, 0, .6), "red": (0xb83030, 0, .6), "lamp": (0xffe0a0, 0, .4)})
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = [arched(h, a, b, 485, 390, 365) for a, b in ((167, 272), (325, 434))] + [arched(h, a, b, 262, 172, 148) for a, b in ((180, 272), (336, 436))]
w1 = s.box(X(143), Y(757), X(200), Y(642))
door = s.box(X(214), .1, X(264), Y(642))
w2 = s.box(X(287), Y(765), X(355), Y(648))
d2 = s.box(X(366), .05, X(420), Y(648))
upper(h, ws, [w1, door, w2, d2], 572, (300,))
h.face(M, 0, Y(575), [w1, door, w2, d2], .02)
h.win(w1, M, 1, 2, -.14, None, M, False, "clear")
h.win(w2, M, 1, 2, -.14, None, M, False, "clear")
h.door(door, M, M, .5, -.3, True, M)
h.door(d2, M, D, .7, -.2, False, D)
for a, b in ((130, 142), (202, 213), (265, 286), (356, 365)):
    f.box(M, X(a), X(b), 0, Y(585), .02, .09)
f.box(D, X(78), W, Y(576), Y(517), 0, .1)
f.box(D, X(78), W, Y(519), Y(512), 0, .14)
# The dark pier with the barber's pole.
f.box(D, X(70), X(130), 0, Y(585), 0, .07)
f.box(D, X(68), X(134), Y(585), Y(566), 0, .14)
for k in range(7):
    f.box(("red", "sash", "iron")[k % 3], X(87), X(110), Y(662) + k * .1, Y(662) + (k + 1) * .1, .07, .14, (4,))
f.box(M, X(134), W, -.9, .02, 0, .03, (4,))
f.box(D, X(70), X(134), -.9, .02, 0, .07, (4,))
h.goods(.5, 2.4, (1.0, 1.5, 2.0), ("red", "sash", "wood"), 6)
h.goods(3.6, 5.2, (1.2, 1.8), ("sash", "wood", "red"), 5)
h.cafe(1.4, -1.0, D)
h.cafe(4.2, -1.0, D)
h.lights(.5, W - .5, Y(572) - .15)
h.save()
