from util_h1 import *

B, D, BL = "brick", "brick:dark", "sash:blue"
h = Block("04", BASE | {B: (0x8d4a34, 0, .9), D: (0x633328, 0, .9), BL: (0x27367c, 0, .5), "in": (0xe6dde8, 0, .8), "wood": (0x6e4a30, 0, .7),
                        "stone:cap": (0x5c4a44, 0, .8), "lamp": (0xffe0b0, 0, .4), "red": (0xa8302a, 0, .6)}, [(118, 398, 845, 245)], 13.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stone:cap"
head = Y(612)
h.body(B, head, floor="wood", cap=0)
big = arched(h, 157, 355, 523, 565, 610)
mid = h.rect(163, 360, 370, 443)
top = arched(h, 205, 322, 245, 268, 313)
h.face(B, head, H, [big, mid, top.intersection(s.box(0, 0, W, H))])
h.win(big, B, 6, 2, -.14, C)
h.win(mid, B, 6, 2, -.14, C)
f.relief("glass", top, -.1, -.1, "none")
f.reveal(B, top.intersection(s.box(0, 0, W, H)), -.1, 0)
for a in (232, 260, 293):
    f.box("sash", X(a), X(a + 5), Y(313), Y(250), -.1, -.06)
f.relief("sash", top.difference(top.buffer(-.08)), -.1, -.04, "none")
hood = arched(h, 153, 360, 488, 540, 562).difference(arched(h, 158, 354, 520, 565, 612))
f.relief(D, hood.difference(big), 0, .08)
f.row(D, X(155), X(368), .22, .11, Y(372 - 10), Y(372 - 18), 0, .1)
for t in np.linspace(.2, np.pi - .2, 17):
    c, ys, r, up = X(256), Y(565), X(355) - X(256), Y(523) - Y(565)
    line(f, B, (c + (r + .04) * np.cos(t), ys + (up + .04) * np.sin(t)), (c + (r + .2) * np.cos(t), ys + (up + .22) * np.sin(t)), .07, .1)
f.box(C, X(153), X(370), Y(322), Y(310), 0, .12)
f.box(D, X(150), X(372), Y(362), Y(343), 0, .14)
f.box(C, X(153), X(362), Y(452), Y(443), 0, .09)
# Curved gable and pinnacles.
g = [(160, 245), (190, 232), (215, 215), (224, 180), (245, 160), (272, 151), (298, 160), (315, 178), (325, 205), (345, 230), (365, 242)]
pts = [(X(a), Y(b)) for a, b in g]
gable = s.Polygon([(X(160), H), *pts, (X(365), H)]).buffer(0).difference(top)
f.relief(B, gable, -.35, 0, "all")
for p, q in zip(pts, pts[1:]):
    line(f, C, p, q, .11, .05)
for a, b, py in ((118, 160, 190), (362, 398, 172)):
    f.box(B, X(a), X(b), H - .1, Y(py), -.35, .07)
    f.gable(C, X(a), X(b), Y(py), .3, -.35, .09, True)
for a, b in ((118, 155), (358, 398)):
    f.box(B, X(a), X(b), 0, Y(492), 0, .1, (0, 4))
    f.box(C, X(a - 4), X(b + 2), Y(497), Y(484), 0, .14)
f.box("red", X(338), X(349), Y(468), Y(450), 0, .08)
# Shop in blue with a blank board.
win = s.box(X(161), Y(790), X(285), Y(678))
door = s.box(X(294), .05, X(348), Y(678))
h.face(BL, DEEP, head, [win, door], .02)
f.box(BL, X(155), X(356), Y(668), Y(620), 0, .1)
h.shopwin(win, BL, 1, BL)
h.door(door, BL, "iron", .4, -.25, True, BL)
h.goods(X(165), X(285), (1.2,), ("red", "sash", "wood"), 5)
h.table(X(225), -1.2)
h.goods(X(170), X(280), (1.7, 2.1), ("red", "sash", "wood"), 5)
h.sign("15", X(300), X(345), Y(662), Y(632), .11, "sash", .18)
h.lights(X(165), X(285), head - .3, -.9, 3)
f.railing("iron", 0, X(160), 0, 1.0, .08)
h.save()
