from common_low2 import *

C, IN = "stucco", "stucco:in"
h = House("16", BASE | {C: (0xe6e4de, 0, .85), IN: (0x8a7a62, 0, .8), "wood": (0x5c3c28, 0, .7), "brick": (0x8a7460, 0, .9),
                        "green": (0x6f7a70, 0, .6), "wood:beam": (0x9c8a6c, 0, .85)}, (143, 420, 590, 362, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(362)
head = 2.75
h.shell(C, head, H, roof="slate", inner=IN, floor="wood")
door = f.opening((X(153) + X(210)) / 2, (X(210) - X(153)) / 2, .12, Y(446), True, 8)
win = h.rect(256, 398, 442, 524)
frame = h.rect(219, 248, 467, 510)
h.face(C, DEEP, H, [door, win])
h.door(s.box(*door.bounds[:2], door.bounds[2], door.bounds[3] - .35), C, "iron", 0, -.25, True, "iron")
top = door.intersection(s.box(0, door.bounds[3] - .35, W, 9))
f.reveal(C, door, -.25, 0)
f.relief("glass", top, -.24, -.24, "none")
h.win(win, C, 3, 1, -.15, "iron", "iron", False, "clear")
f.box("iron", *[v for v in (X(219), X(248))], Y(510), Y(467), 0, .05)
f.box("sash", X(222), X(245), Y(506), Y(472), .05, .056, (4,))
for a, b, y0, y1, word, word2 in ((157, 205, 409, 440, "GARLIC", "& SHOTS"), (254, 401, 415, 437, "OLSSONS", None)):
    f.box("iron", X(a), X(b), Y(y1), Y(y0), 0, .04)
    if word2:
        h.sign(word, X(a) + .06, X(b) - .06, Y((y0 + y1) / 2), Y(y0) - .04, .042, "sash")
        h.sign(word2, X(a) + .06, X(b) - .06, Y(y1) + .04, Y((y0 + y1) / 2) - .03, .042, "sash")
    else:
        h.sign("Bröderna", X(258), X(306), Y(433), Y(419), .042)
        h.sign(word, X(307), X(398), Y(434), Y(417), .042)
# Garland of painted bulbs.
for x in range(162, 405, 11):
    y = 381 + (4 if (x // 11) % 2 else 0)
    f.box("green", X(x), X(x) + .13, Y(y + 7), Y(y), 0, .02, (4,))
for y in range(392, 505, 11):
    x = 408 + (3 if (y // 11) % 2 else -3)
    f.box("green", X(x), X(x) + .12, Y(y + 8), Y(y), 0, .02, (4,))
f.box("stone", 0, W, H, H + .06, -.34, .04)
f.box("stone", X(150), X(214), 0, .12, -.25, .1)
f.railing("iron", X(219), W - .05, 0, Y(517) if Y(517) > .9 else 1.2, .11, .2)
f.box("iron", X(176), X(186), Y(382), Y(366), 0, .05)
h.goods(1.2, W - .4, (1.6, 2.1), ("sash", "green", "wood"), 8)
for c in (2.6, 4.2):
    h.table(c, -.9)
# Timber shoring between the walls of the neighbours, above the house.
def beam(p, q, d, t=.16):
    f.beam("wood:beam", (X(p[0]), Y(p[1])), (X(q[0]), Y(q[1])), t, t, d)
for d, k, pts in ((-.3, 0, None), (-4.0, 1, None)):
    for x0, x1, y in ((163, 386, 188), (172, 383, 264)):
        beam((x0 if not k else 150, y + 8 * k), (x1 if not k else 413, y + 8 * k), d)
    for p, q in (((163, 110), (244, 182)), ((386, 100), (306, 182)), ((244, 194), (172, 270)), ((306, 194), (384, 270)),
                 ((180, 270), (238, 342)), ((374, 270), (316, 342)), ((244, 270), (186, 325)), ((310, 270), (368, 325))):
        if not k or p[1] < 200:
            beam(p, q, d)
for a, b, y in ((150, 172, 110), (385, 413, 100)):
    f.box("brick", X(a), X(a) + .3 if a < 200 else X(b), H, Y(y), -4.3, -.05, (0,))
h.save()
