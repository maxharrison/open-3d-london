from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "sash:black"
G = "sash:green"
h = Block("98", BASE | {B: (0x2a2c30, 0, .9), IN: (0xc09468, 0, .8), D: (0x1b1d20, 0, .5), G: (0x1d5054, 0, .5),
                        "gold": (0xc8bc8c, .2, .4), "wood": (0x6a4426, 0, .7), "lamp": (0xffb050, 0, .4)}, [(128, 412, 728, 272)], 9.6)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(548)
# The survey's greater height is a storey set back from the street.
h.j["roofs"] = [{"from_front": 0, "to": 2.8, "height": H}, {"from_front": 2.8, "to": 11.6, "height": 12.2}]
h.H = H
h.body(B, head, inner=IN, floor="wood") if False else None
Block.body(h, B, head, "slate", IN, "wood", 3.0)
top, mid = h.rect(190, 345, 322, 388), h.rect(178, 340, 460, 546)
h.face(B, head, H, [top, mid])
h.win(mid, B, 9, 3, -.16, S, D, False)
h.win(top, B, 1, 1, -.16, S, D, False)
x0, y0, x1, y1 = top.bounds
a, b = X(226), X(316)
for c in (a, b):
    f.box(D, c - .05, c + .05, y0, y1, -.15, -.08, (4,))
for k in range(1, 5):
    c = a + (b - a) * k / 5
    f.box("sash", c - .015, c + .015, y0, y1, -.15, -.13, (4,))
for k in (1, 2):
    y = y0 + (y1 - y0) * k / 3
    f.box("sash", a, b, y - .015, y + .015, -.15, -.13, (4,))
# The two casements stand open.
for c, e in ((x0, x0 + .55), (x1, x1 - .55)):
    p = [f.at(c, y0, -.05), f.at(e, y0, .14), f.at(e, y1 + .25, .14), f.at(c, y1 + .05, -.05)]
    f.m.add("glass", [[p[0], p[1], p[2]], [p[0], p[2], p[3]], [p[2], p[1], p[0]], [p[3], p[2], p[0]]])
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        f.m.beam("sash", p[i], p[j], .05, .04, f.normal)
h.parapet(B, H, S)
f.railing("iron", .05, W - .05, H + .07, H + .85, -.15, .14)
# Dark shop: flats door, open doorway and the green shop.
door = s.box(X(140), .05, X(184), Y(628))
open_ = s.box(X(196), .05, X(232), Y(628))
over = [s.box(X(140), Y(624), X(184), Y(592)), s.box(X(196), Y(624), X(232), Y(598))]
win = s.box(X(248), Y(700), X(354), Y(626))
h.face(D, DEEP, head, [door, open_, win, *over])
h.door(door, D, D, 0, -.2, False, D)
h.door(open_, D, "wood", 0, -.5, True, D)
for w in over:
    h.win(w, D, 1, 1, -.14, None, D, False)
f.box(D, 0, W, Y(552), Y(542), 0, .08)
f.box(G, X(236), X(368), 0, Y(706), 0, .08)
for a_, b_ in ((236, 246), (356, 368)):
    f.box(G, X(a_), X(b_), Y(706), Y(622), 0, .08)
f.box(G, X(236), X(368), Y(622), Y(596), 0, .1)
f.cornice(G, X(234), X(370), Y(597), Y(590), .1)
h.shopwin(win, D, 3, G, 2)
h.sign("THIN WHITE DUKE", X(250), X(362), Y(618), Y(602), .11, "gold", .14)
h.cafe(X(285), -.9)
h.goods(X(255), X(345), (1.5, 2.0), ("wood", "gold", "lamp"), 5)
h.lights(X(250), X(350), head - .4, -.9, 3)
h.save()
