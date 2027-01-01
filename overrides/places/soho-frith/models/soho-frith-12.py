from block import *

Y_, R, C, O, IN, D = "brick", "brick:red", "stone", "brick:orange", "stucco:in", "sash:dark"
h = Block("12", BASE | {Y_: (0x8c7450, 0, .9), R: (0x8a4636, 0, .9), C: (0xaaa596, 0, .85), O: (0x9c5d45, 0, .9), IN: (0xcfc3a8, 0, .8),
                        D: (0x353a40, .2, .5), "lamp": (0xffd890, 0, .4)}, [(50, 1765, 850, 215), (487, 810, 800, 75)], H=14.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
cut = [0, X(665), X(1205), X(1340), W]
head = 3.6
h.parts(head, [(cut[0], cut[1], 12.4, Y_, "slate"), (cut[1], cut[2], 14.3, C, "slate"), (cut[2], cut[3], 13.8, O, "slate"), (cut[3], W, 14.3, C, "slate")], inner=IN)
h.use(0)
# Yellow brick, its ground floor behind the hoarding.
brick = h.wins([(297, 345), (480, 532), (553, 603)], 365, 440) + h.wins([(297, 345), (480, 532), (553, 603)], 535, 635)
h.face(Y_, DEEP, 12.4, brick, 0, cut[0], cut[1])
for w in brick:
    h.win(w, Y_, 1, 2, -.14)
    h.lintel(R, w, .22, .025, .06)
f.box(C, 0, cut[1], 12.4, 12.48, -.4, .05)
for a in (2.6, 7.2):
    f.box(C, a, a + 2.0, 12.1, 13.3, -2.4, -1.6, (0,))
    f.box("glass", a + .15, a + 1.85, 12.6, 13.15, -1.6, -1.57, (4,))
f.box(Y_, 2.2, 4.4, 12.0, 16.4, -2.6, -1.9, (0,))
f.box(C, 2.1, 4.5, 16.4, 16.6, -2.7, -1.8)
# The two stone buildings.
def stone(s0, s1, bays, top_px, bot_px, p0, p1, ground):
    glass = [s.box(X(a), Y(bot_px), X(b), Y(top_px)) for a, b in bays]
    h.face(C, DEEP, H, glass + ground, 0, s0, s1)
    for w in glass:
        x0, y0, x1, y1 = w.bounds
        f.reveal(C, w, -.25, 0)
        f.relief("glass", w, -.25, -.25, "none")
        f.box(D, x0, x1, Y(p1), Y(p0), -.25, -.14, (4,))
        for a in (x0, (x0 + x1) / 2 - .09, x1 - .1):
            f.box(D, a, a + (.18 if x0 < a < x1 - .2 else .1), y0, y1, -.25, -.1, (0, 1, 4))
        for a in (.25, .75):
            f.box(D, x0 + (x1 - x0) * a - .02, x0 + (x1 - x0) * a + .02, y0, y1, -.25, -.22, (0, 1, 4))
        for y in (y0 + .02, y1 - .06, y1 - .65, Y(p1) - .65):
            f.box(D, x0, x1, y, y + .05, -.25, -.21, (4,))
    f.box(C, s0, s1, Y(648), Y(612), 0, .14)
    f.box(C, s0, s1, Y(312), Y(270), 0, .08)
    f.box(C, s0, s1, Y(270), Y(232), 0, .15)
    f.box(C, s0, s1, H, H + .08, -.5, .1)
    for a in (s0, s1 - .55):
        f.box(C, a, a + .55, Y(612), Y(312), 0, .07, (0, 4))
        f.box(C, a + .1, a + .45, Y(410), Y(312), .07, .15, (4,))
stone(cut[1], cut[2], ((747, 940), (987, 1170)), 335, 605, 432, 490, [])
doors = [s.box(X(a), .03, X(b), Y(c)) for a, b, c in ((1556, 1592, 672), (1646, 1692, 695))]
garage = s.box(X(1368), .1, X(1510), Y(676))
stone(cut[3], W, ((1362, 1512), (1555, 1690)), 365, 600, 448, 500, doors + [garage])
h.shopwin(garage, C, 3, D)
for w in doors:
    h.door(w, C, D, .5, -.3, True, D)
f.box(D, X(1370), X(1508), Y(786), Y(731), -.12, -.06)
# The red stair bay.
win = [h.rect(1245, 1280, 298, 350), h.rect(1232, 1297, 432, 525)] + h.wins([(1230, 1262), (1276, 1308)], 585, 650)
doors = [s.box(X(a), .03, X(b), Y(722)) for a, b in ((1218, 1255), (1273, 1310))]
h.face(O, DEEP, 13.8, win + doors, 0, cut[2], cut[3])
for w in win:
    h.win(w, O, 2, 2, -.16, C, D)
for py in (400, 570):
    f.box(C, cut[2], cut[3], Y(py + 10), Y(py - 10), 0, .04, (4,))
f.box(C, cut[2], cut[3], 13.8, 13.9, -.4, .06)
f.box(D, cut[2], cut[3], Y(682), Y(655), 0, .14)
for a, b in ((1207, 1218), (1258, 1270), (1312, 1338)):
    f.box(D, X(a), X(b), 0, Y(682), 0, .08, (0, 4))
for w in doors:
    h.door(w, O, D, .5, -.25, True, D)
# Frith Street: the yellow brick house with the curved gable.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
a = h.wins([(562, 598), (642, 687)], 215, 295) 
a[0], a[1] = h.rect(562, 597, 238, 300), h.rect(642, 687, 188, 258)
b = [h.rect(*q) for q in ((529, 563, 383, 450), (597, 640, 352, 420), (680, 733, 315, 390))]
c = [h.rect(*q) for q in ((529, 563, 510, 585), (596, 639, 492, 575), (678, 731, 470, 562))]
eaves = Y(190)
h.face(Y_, DEEP, eaves, a + b + c)
gable = s.Polygon([(X(p), Y(q)) for p, q in ((487, 192), (525, 182), (535, 118), (590, 100), (602, 62), (655, 48), (728, 58), (740, 95), (775, 88), (785, 115), (810, 125), (810, 192))]).intersection(s.box(0, eaves, W, 99))
gable = gable.difference(s.union_all(a))
f.relief(Y_, gable, 0, 0, "none")
f.relief(Y_, gable, -.4, 0, "all", False)
for w in a + b + c:
    h.win(w, Y_, 2, 2, -.14)
for w in a + b:
    h.lintel(R, w, .24, .03, .1)
    h.lintel(C, s.box(w.centroid.x - .04, w.bounds[1], w.centroid.x + .04, w.bounds[3]), .34, .045, .04)
for w in c:
    x0, _, x1, y1 = w.bounds
    f.relief(R, s.Polygon([(x0 - .22, y1), (x1 + .22, y1), (x1 + .12, y1 + .3), ((x0 + x1) / 2, y1 + .46), (x0 - .12, y1 + .3)]), 0, .03)
    f.box(C, (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y1, y1 + .5, 0, .06, (4,))
for py in (468, 355):
    f.box(R, 0, W, Y(py + 5), Y(py - 5), 0, .025, (4,))
f.box(R, X(605), X(650), Y(150), Y(105), 0, .04)
f.box(D, 0, W, Y(605), Y(585), 0, .1)
h.use(0)
h.save()
