from block import *

C, K, O, R = "brick", "wood", "lamp", "red"
h = Block("155", BASE | {C: (0x2c2a2a, 0, .9), K: (0x1a1b1c, 0, .5), O: (0xffb55a, 0, .4), R: (0x7d3b30, 0, .7),
                         "green": (0x47683a, 0, .8)}, [(148, 463, 749, 90)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(536)
h.body(C, head)
cols = [(224, 268), (334, 380)]
rows = [h.wins(cols, a, b) for a, b in ((170, 218), (285, 360), (423, 518))]
ws = [w for r in rows for w in r]
h.face(C, head, H, ws)
h.glaze(rows[0], C, 3, 2, "stone", d=-.1)
h.glaze(rows[1] + rows[2], C, 3, 4, "stone", d=-.1)
for w in ws:
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, (y0 + y1) / 2 - .04, (y0 + y1) / 2 + .04, -.1, -.06)
    f.relief(K, s.Polygon([(x0, y1), (x1, y1), (x1 + .1, y1 + .24), (x0 - .1, y1 + .24)]), 0, .025)
h.parapet(C, H, K)
# Two roof windows behind the parapet.
for a, b in ((238, 294), (340, 394)):
    f.box("slate", X(a), X(b), H - .35, H + .65, -1.9, -.8, (0,))
    f.box("sash", X(a) + .15, X(b) - .15, H + .05, H + .5, -.8, -.77, (4,))
    f.box("glass", X(a) + .22, X(b) - .22, H + .12, H + .43, -.77, -.76, (4,))
# Drain pipe.
f.box("iron", X(438), X(444), head, Y(110), 0, .08)
f.box("iron", X(426), X(446), Y(122), Y(108), 0, .12)
# Shop front and the arched door with its round lamp.
door = f.opening(X(188), (X(206) - X(170)) / 2, .04, Y(590), True, 8)
w1 = s.box(X(236), Y(682), X(326), Y(593))
w2 = s.box(X(334), Y(682), X(420), Y(593))
h.face(C, DEEP, head, [door, s.box(X(216), DEEP, X(440), head)])
h.face(K, DEEP, head, [w1, w2, s.box(0, DEEP, X(216), head), s.box(X(440), DEEP, W, head)], -.004)
f.reveal(K, door, -.3, 0)
f.relief(K, door, -.3, -.3, "none")
f.relief("sash", s.box(X(178), Y(606), X(198), Y(590)), -.29, -.28, "none")
f.surround("stone", door, .08, 0, .04, False)
f.box("iron", X(193), X(196), 1.0, 1.1, -.3, -.24)
for w in (w1, w2):
    h.win(w, K, 2, 1, -.16, None, K, False, "clear")
f.box(K, X(216), X(440), Y(586), Y(542), 0, .08)
f.cornice(K, X(214), X(442), Y(544), Y(528), .15)
House.sign(h, "PADELLA", X(350), X(434), Y(576), Y(576) + .3, .07, "sash", .15)
f.bump(O, X(178), Y(573), .2, .02, .14, 8)
f.box("sash", X(212), X(222), Y(660), Y(640), 0, .05)
for a in (258, 288, 318, 348, 378, 408):
    f.bump(O, X(a), Y(628), .12, -.7, .1, 6)
    f.box("iron", X(a) - .008, X(a) + .008, Y(624), head, -.71, -.69, (0, 1))
h.goods(2.2, 5.6, (1.4, 1.9), ("stone", R, "green", O), 9)
h.counter(2.4, 5.4, "stone", K)
h.cafe(2.6, -.9)
h.cafe(4.6, -1.0)
h.save()
