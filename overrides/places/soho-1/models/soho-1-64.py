from block import *
B, P, IN = "brick", "stucco:blue", "stucco:in"
h = Block("64", BASE | {B: (0x7e4130, 0, .9), P: (0x52687a, 0, .7), "stone:gilt": (0xa8906c, 0, .8), IN: (0x8a4430, 0, .8),
                        "wood": (0x5a3826, 0, .7), "red": (0xc02c20, 0, .5), "gold": (0xf0b040, .2, .4)}, [(150, 430, 749, 200)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
G = "stone:gilt"
head = Y(590)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(227, 263), (326, 361)], 250, 303), h.wins([(225, 269), (326, 369)], 347, 410), h.wins([(227, 270), (328, 372)], 475, 548)]
flat = [w for r in rows for w in r]
h.face(B, head, H, flat)
for w in flat:
    h.win(w, B, 2, 2, -.16, "stone:gilt", "sash")
    h.lintel("iron", w, .12, .02, .02)
h.parapet(B, H, B)
f.box("sash", X(161), X(195), Y(525), Y(505), 0, .03)
f.box("iron", X(383), X(389), Y(530), H - .5, 0, .1)
f.lathe("iron", X(311), .06, [(.04, Y(350)), (.3, Y(332)), (.04, Y(316))], 8)
win = s.box(X(209), .65, X(338), Y(612))
door = s.box(X(345), .05, X(397), Y(627))
side = s.box(X(154), .65, X(182), Y(600))
h.face(P, DEEP, head, [side, win, door], .02)
h.shopwin(side, P, 1, P)
h.shopwin(win, P, 3, P)
h.door(door, P, P, 0, -.2, True, P)
f.box("red", X(372), X(391), 1.5, 2.4, -.19, -.17)
f.box(P, 0, W, head, Y(585), 0, .09)
f.box(G, X(150), X(414), Y(586), Y(564), 0, .06)
f.cornice(P, 0, W, Y(562), Y(547), .14, ends=False)
f.box("red", X(214), X(405), Y(597), Y(587), .03, .14)
f.box("iron", X(337), X(412), Y(586), Y(568), .1, .115)
h.sign("BAR SHU", X(343), X(406), Y(585) + .005, Y(569) + .005, .105, "sash", .17)
for a, b in ((150, 154), (184, 207), (397, 425)):
    f.box(P, X(a), X(b), 0, Y(565), .02, .1, (0, 4))
for a in (188, 198, 405, 415):
    f.box(P, X(a), X(a + 4), .5, Y(600), .1, .12, (4,))
for px in (196, 346, 418):
    f.box("gold", X(px) - .1, X(px) + .1, Y(636), Y(615), .08, .14)
for px in (229, 270, 312):
    f.lathe("red", X(px), -.35, [(.06, Y(638)), (.15, Y(628)), (.06, Y(618))], 6)
for px in (250, 310):
    h.cafe(X(px), -.9)
h.goods(.6, W - .6, (1.6, 2.1), ("sash", "gold", "red", "wood"), 7)
h.chimneys(B, H)
h.save()
