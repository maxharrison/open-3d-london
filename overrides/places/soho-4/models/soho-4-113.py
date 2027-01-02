from block import *

B, C, P, D = "brick", "stone", "stucco:pale", "sash:dark"
h = Block("113", BASE | {B: (0x8a5444, 0, .9), C: (0xc4ac94, 0, .85), P: (0xbdbab2, 0, .8), D: (0x222423, 0, .5),
                         "sash": (0xd6d4cc, 0, .6), "wood": (0x5c4028, 0, .7), "lamp": (0xffc060, 0, .4), "in": (0x9a8570, 0, .9)},
          [(148, 480, 900, 20)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(710)
h.body(B, head, floor="wood")
ups = h.wins([(177, 282), (314, 427)], 140, 212) + h.wins([(177, 282), (314, 427)], 272, 388)
h.face(B, head, H, ups + [s.box(X(176), head, X(424), Y(478))])
for i, w in enumerate(ups):
    h.win(w, B, 3, 1 if i < 2 else 2, -.16, None)
    x0, y0, x1, y1 = w.bounds
    f.box(B, x0 - .04, x1 + .04, y0 - .12, y0, 0, .07, (4,))
    f.box(B, x0, x1, y1, y1 + .16, 0, .025, (4,))
for py in (112, 262):
    h.band(C, py, .22, .03, X(165), X(448))
h.band(C, 478, .3, .02, 0, X(176))
h.band(C, 478, .3, .02, X(430), W)
# The wide bay: a sloped hood, six lights and a pale apron.
x0, x1 = X(174), X(426)
m = f.m
m.hexa(P, [f.at(x0, Y(468), .14), f.at(x1, Y(468), .14), f.at(x1, Y(468), 0), f.at(x0, Y(468), 0),
           f.at(X(155), Y(390), .15), f.at(X(448), Y(390), .15), f.at(X(448), Y(390), 0), f.at(X(155), Y(390), 0)], (3,))
f.box(D, X(153), X(450), Y(390), Y(376), 0, .15, (4,))
bay = s.box(x0, Y(606), x1, Y(476))
f.box("glass", x0, x1, Y(606), Y(476), 0, .06, (0, 1, 3, 4, 5))
for k in range(7):
    c = x0 + k * (x1 - x0) / 6
    w = .06 if k % 2 == 0 else .025
    f.box("sash", c - w, c + w, Y(606), Y(476), .06, .1, (0, 1, 4))
for py in (476, 523, 604):
    f.box("sash", x0, x1, Y(py) - .04, Y(py) + .04, .06, .11, (4,))
f.box("sash", x0 - .05, x1 + .05, Y(476), Y(468), 0, .13, (4,))
f.box(P, x0, x1, Y(634), Y(606), 0, .11, (4,))
for k in range(4):
    c = x0 + k * (x1 - x0) / 3
    f.box("sash", c - .05, c + .05, Y(632), Y(608), .11, .13, (4,))
f.box(P, x0, x1, Y(710), Y(634), 0, .14, (4,))
# The dark shop with its doors.
door = s.box(X(262), 0, X(330), Y(760))
shops = [s.box(X(188), .5, X(255), Y(760)), s.box(X(337), .5, X(410), Y(760))]
band = [s.box(X(188), Y(750), X(255), Y(718)), s.box(X(262), Y(750), X(330), Y(718)), s.box(X(337), Y(750), X(410), Y(718))]
h.face(B, DEEP, head, [s.box(X(184), 0, X(416), head)])
h.face(D, DEEP, head, [door] + shops + band, -.14, X(184), X(416))
f.reveal(B, s.box(X(184), 0, X(416), head), -.14, 0)
h.door(s.box(X(262), 0, X(296), Y(760)), D, D, glazed=True, frame=D, d=-.28)
h.door(s.box(X(296), 0, X(330), Y(760)), D, D, glazed=True, frame=D, d=-.28)
for w in shops + band:
    h.shopwin(w, D, 2, D)
h.parapet(B, H, D)
f.box("iron", X(143), X(153), 0, H - .3, 0, .12, (4,))
for py in (150, 300, 450, 600, 750):
    f.box("iron", X(141), X(155), Y(py), Y(py) + .12, 0, .14, (4,))
f.box("stone", X(178), X(422), -.02, .06, -.14, .08)
h.cafe(1.4, -1.0)
h.cafe(4.2, -1.1)
h.goods(1.0, 4.6, (1.4, 1.9), ("sash", "wood", "lamp"), 8)
h.lights(1.0, 4.6, 2.5, -.9, 3)
h.counter(2.0, 3.8, "wood", D)
h.save()
