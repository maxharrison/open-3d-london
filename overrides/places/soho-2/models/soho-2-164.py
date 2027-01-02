from mine_h8 import *

D, Bl, Yl = "brick", "stucco:blue", "sash:yellow"
h = Block("164", BASE | WARM | {D: (0x3a3b3e, 0, .9), Bl: (0x1f2a58, 0, .6), Yl: (0xe0c840, 0, .6), "stucco:white": (0xbfc0bc, 0, .8), "wood": (0x5a4030, 0, .7), "red": (0xa8302a, 0, .6)},
          [(62, 422, 620, 300)], 5.6)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(412)
h.body(D, head)
door = R(h, 95, 162, 425, 605)
win = R(h, 190, 416, 418, 598)
h.face(D, DEEP, head, [door, win])
h.door(door, D, "iron", .3, -.2, False, "iron")
f.box("red", door.bounds[0] + .06, door.bounds[2] - .06, Y(463), Y(452), -.19, -.17)
h.shopwin(win, D, 3, "iron", 2)
for a in (470, 484, 498, 512):
    f.box(Yl, X(215), X(340), Y(a + 4), Y(a), -.19, -.18)
h.face(D, head, H, [], .02)
f.box("stucco:white", X(82), X(178), Y(420), Y(335), .02, .05)
f.box(Bl, X(182), W - .02, Y(410), Y(310), .02, .08)
h.sign("COURT", X(222), X(338), Y(343), Y(326), .1, Yl, .17)
h.sign("SECURITY", X(238), X(385), Y(370), Y(353), .1, Yl, .17)
h.sign("LOCKSMITHS", X(248), X(414), Y(397), Y(380), .1, Yl, .17)
f.box("sash", X(122), X(134), Y(415), Y(362), .06, .14)
h.counter(1.0, 3.2, "stone", "wood")
h.goods(.5, 3.6, (1.4, 1.9), ("sash", "iron", "red"), 6)
h.lights(.6, 3.4, 2.5, -.8, 2)
roof_edge(h, D, H, "iron")
h.keep = ("stucco:blue", "stucco:white")
h.save()
