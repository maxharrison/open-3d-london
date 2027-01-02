from block import *
from white_h2 import *

P = "stucco"
h = Block("28", BASE | {P: (0xdcdad3, 0, .85), "brick": (0x80453a, 0, .9), "stone": (0xcfccc2, 0, .8), "iron": (0x5b5e58, .2, .5),
                        "in": (0xf2d27a, 0, .7), "yellow": (0xd8ac22, 0, .6), "red": (0xa8302a, 0, .6),
                        "blue": (0x2b55a0, 0, .6), "wood": (0x8a6a48, 0, .7)}, [(140, 697, 920, 25)], 16.3)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(690)
h.keep = ("red", "blue", "yellow", "brick")
h.body(P, head, inner="in", floor="in")
xs = [(197, 292), (350, 452), (510, 613)]
wins = [w for y0, y1 in ((265, 332), (386, 492), (543, 662)) for w in h.wins(xs, y0, y1)]
attic = h.wins([(205, 290), (358, 452), (515, 610)], 118, 165)
h.face(P, head, H, wins + attic)
windows(h, P, wins)
for w in attic:
    h.win(w, P, 4, 1, -.25, None, split=False)
piers = [(150, 190), (297, 343), (459, 505), (622, 680)]
for y0, y1 in ((660, 535), (490, 385), (335, 245), (170, 95)):
    stripes(h, piers, y0, y1)
for py, dp, t in ((673, .14, .22), (512, .1, .16), (358, .09, .14), (230, .25, .35), (188, .16, .25), (75, .3, .4)):
    f.cornice(P, 0, W, Y(py), Y(py) + t, dp, ends=False)
f.box(P, 0, W, H, H + .12, -.4, .03)
f.box("stone", X(678), X(686), Y(640), Y(215), .02, .1)
# Shop with its brown steel frame and the door to the flats.
w1 = s.box(X(182), Y(858), X(287), Y(712))
door = s.box(X(292), .04, X(383), Y(790))
over = s.box(X(292), Y(742), X(383), Y(712))
w2 = s.box(X(388), Y(858), X(497), Y(712))
flat = s.box(X(549), .25, X(619), Y(806))
fl = s.box(X(552), Y(800), X(617), Y(780))
h.face(P, DEEP, head, [w1, door, over, w2, s.box(X(287), Y(790), X(388), Y(742)), flat, fl])
h.shopwin(w1, P, 2, "iron")
h.shopwin(w2, P, 2, "iron")
h.shopwin(over, P, 2, "iron")
for w in (w1, w2):
    x0, _, x1, _ = w.bounds
    f.box("iron", x0, x1, 0, Y(858), -.16, -.04)
    f.box("iron", x0, x1, Y(752), Y(746), -.16, -.12)
half = (X(292) + X(383)) / 2
h.door(s.box(X(292), .04, half, Y(790)), P, "iron", glazed=True, frame="iron")
h.door(s.box(half, .04, X(383), Y(790)), P, "iron", glazed=True, frame="iron")
f.box("iron", X(286), X(389), Y(788), Y(742), -.18, .04)
House.sign(h, "G", X(302), X(322), Y(767) - .2, Y(767) + .2, .045, "blue", .18)
House.sign(h, "O", X(322), X(342), Y(767) - .2, Y(767) + .2, .045, "sash", .18)
House.sign(h, "L", X(343), X(357), Y(767) - .2, Y(767) + .2, .045, "yellow", .18)
House.sign(h, "F", X(358), X(374), Y(767) - .2, Y(767) + .2, .045, "red", .18)
h.door(flat, P, "iron", frame="iron")
h.win(fl, P, 4, 1, -.18, None, "iron", False)
for a, b in ((527, 546), (625, 647), (148, 175)):
    f.box(P, X(a), X(b), 0, Y(775), 0, .1)
    f.box(P, X(a) - .05, X(b) + .05, Y(775), Y(752), 0, .13)
    f.box(P, X(a), X(b), Y(752), Y(690), 0, .14)
for a, m in ((210, "red"), (268, "iron")):
    f.box(m, X(a) - .22, X(a) + .22, 1.5, 2.1, -.62, -.58)
    f.box("iron", X(a) - .3, X(a) + .3, 2.1, 2.13, -.62, -.58)
h.goods(.9, 3.0, (1.0,), ("sash", "yellow", "blue"), 3)
h.goods(4.4, 6.2, (.9, 1.5), ("sash", "iron", "red"), 3)
f.box("yellow", 3.35, 3.75, .04, 2.2, -2.43, -2.3)
h.lights(.4, X(500), head - .15, -.7, 4, "sash")
h.save()
