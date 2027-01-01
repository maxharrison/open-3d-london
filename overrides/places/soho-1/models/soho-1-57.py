from block import *
B, Y_, IN = "brick", "stucco:yellow", "stucco:in"
h = Block("57", BASE | {B: (0x625041, 0, .9), "brick:dark": (0x46382f, 0, .9), Y_: (0xd9a92a, 0, .7), IN: (0xe8c884, 0, .8),
                        "wood": (0x8a5a2c, 0, .7), "red": (0xb8481f, 0, .6)}, [(112, 382, 749, 134)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(564)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(148, 188), (233, 276), (320, 362)], a, b) for a, b in ((188, 252), (309, 386), (446, 534))]
flat = [w for r in rows for w in r]
h.face("brick:dark", head, Y(392), rows[2])
h.face(B, Y(392), H, rows[0] + rows[1])
for w in flat:
    h.win(w, B, 3, 4 if w in rows[2] else 3, sill="sash")
    h.lintel("brick:dark", w, .22, .025, .06)
h.band("sash", 392, .12, .06)
h.band("sash", 258, .09, .05)
h.parapet(B, H)
# Yellow shopfront: door to the shop, the window, the flats door.
d1 = s.box(X(137), .05, X(186), Y(612))
win = s.box(X(190), Y(706), X(301), Y(594))
d2 = s.box(X(313), .05, X(349), Y(601))
h.face(Y_, DEEP, head, [d1, win, d2], .02)
h.door(d1, Y_, "red", Y(590) - Y(612) if False else .4, -.22, True, Y_)
h.shopwin(win, Y_, 2, Y_)
h.door(d2, Y_, "sash", .3, -.16, False, Y_)
f.box("iron", 0, W, head, Y(548), 0, .14)
f.box(Y_, 0, W, Y(590), head, .02, .1)
f.box("red", X(190), X(301), Y(624), Y(596), -.14, -.11)
h.sign("MONGA", X(198), X(292), Y(620), Y(600), -.108, "sash", .18)
h.counter(.4, 1.6, "stone", "red", -1.6)
h.goods(2.0, W - .4, (1.3, 1.8), ("red", "sash", "wood"), 6)
h.cafe(X(245), -.8)
h.lights(.4, W - .4, 2.45, -.8, 3, "stone")
h.chimneys(B, H)
h.save()
