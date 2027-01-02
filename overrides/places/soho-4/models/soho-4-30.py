from block import *
from white_h2 import *

P, C = "stucco", "stucco:cream"
h = Block("30", BASE | {P: (0xd9d5c9, 0, .85), "brick": (0x80453a, 0, .9), C: (0xd8d3b4, 0, .85), "stone": (0xcbc6b6, 0, .8),
                        "wood": (0x2f3334, 0, .6), "in": (0xe8cfa0, 0, .7), "lamp": (0xffd890, 0, .4), "shelf": (0xb08a5c, 0, .7)},
          [(162, 692, 922, 160)], 13.9)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(692)
h.body(P, head, inner="in", floor="shelf")
xs = [(197, 304), (363, 470), (536, 643)]
wins = [w for y0, y1 in ((258, 330), (376, 495), (544, 670)) for w in h.wins(xs, y0, y1)]
h.face(P, head, H, wins)
windows(h, P, wins)
piers = [(170, 192), (310, 358), (478, 532), (650, 678)]
for y0, y1 in ((668, 530), (488, 370), (330, 240)):
    stripes(h, piers, y0, y1)
for py, dp, t in ((686, .14, .22), (515, .12, .2), (358, .1, .16), (210, .2, .3), (178, .35, .35)):
    f.cornice(P, 0, W, Y(py), Y(py) + t, dp, ends=False)
f.box("stone", X(172), X(178), Y(650), Y(230), .02, .1)
f.box("stone", X(682), X(690), Y(640), Y(215), .02, .1)
# The attic storey, set a little back, with its curved pediment.
aw = [h.rect(a, b, 92, 155) for a, b in ((283, 357), (388, 460), (492, 563))]
wall = s.box(X(250), H, X(605), Y(45))
f.relief(C, wall.difference(s.union_all(aw)), -.4, -.4, "none")
f.relief(C, wall, -1.0, -.4, "all", False)
for w in aw:
    h.win(w, C, 2, 2, -.55, C, split=False)
for a in (252, 362, 466, 575):
    f.box(C, X(a), X(a + 24), H, Y(70), -.4, -.3)
f.cornice(C, X(247), X(608), Y(58), Y(38), .2, -.4)
f.gable(C, X(372), X(488), Y(38), Y(12) - Y(38), -1.0, -.3, True)
# Dark shop front, the side door and its pediment.
sw = s.box(X(198), Y(910), X(322), Y(768))
dr = s.box(X(327), .04, X(374), Y(806))
dl = s.box(X(327), Y(800), X(374), Y(768))
w2 = s.box(X(379), Y(910), X(505), Y(768))
side = s.box(X(586), .04, X(655), Y(805))
top = s.box(X(586), Y(800), X(655), Y(722))
h.face("wood", DEEP, Y(712), [sw, dr, dl, w2], s0=X(190), s1=X(526))
h.face(P, DEEP, Y(712), [], s0=0, s1=X(190))
h.face(P, DEEP, Y(712), [side, top], s0=X(526), s1=W)
h.face(P, Y(712), head, [])
h.shopwin(sw, "wood", 2, "wood")
h.shopwin(w2, "wood", 2, "wood")
h.win(dl, "wood", 1, 1, -.18, None, "wood", False, "clear")
h.door(dr, "wood", "wood", glazed=True, frame="wood")
f.box("wood", X(198), X(505), Y(800), Y(795), -.16, -.11)
House.sign(h, "AUTRY", X(290), X(412), Y(742) - .18, Y(742) + .18, .02, "sash", .18)
h.door(side, P, "wood", d=-.35, frame="wood")
f.relief("iron", top, -.3, -.3, "none")
f.reveal(P, top, -.3, 0)
for a, b in ((167, 188), (534, 582), (660, 686)):
    f.box(P, X(a), X(b), 0, Y(735), 0, .1)
    f.box(P, X(a) - .05, X(b) + .05, Y(735), Y(712), 0, .14)
f.box("stone", X(660) + .1, X(660) + .25, 1.2, 1.5, .1, .12)
f.pediment(P, X(564), X(697), Y(688), .6, 0, .1)
f.bump("stone", X(630), Y(662), .18, .02, .12)
h.goods(.5, 2.9, (.8, 1.4), ("sash", "shelf", "iron"), 3)
h.goods(3.9, 5.9, (.8, 1.3), ("sash", "iron"), 4)
for a in (250, 418):
    f.box("iron", X(a) - .18, X(a) + .18, .04, 1.05, -1.1, -.8, (0,))
h.lights(.5, X(500), head - .3, -1.3, 5)
h.save()
