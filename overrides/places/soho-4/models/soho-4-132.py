from util_h7 import *

C, R, IN = "stucco", "sash:red", "stucco:in"
h = Block("132", BASE | {C: (0xd9d2bc, 0, .85), IN: (0xc8a47c, 0, .8), R: (0xc43e2c, 0, .6), "sash:dark": (0x22242a, 0, .6),
                         "wood": (0x6a4428, 0, .7), "green": (0x3c6232, 0, .8), "red": (0x8c2c28, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(164, 372, 570, 188)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
D = "sash:dark"
head = Y(440)
h.body(C, head, inner=IN, floor="wood")
ups = [h.rect(a, b, y0, y1) for y0, y1 in ((235, 285), (340, 402)) for a, b in ((218, 248), (284, 314))]
flat = s.box(X(176), .35, X(202), Y(457))
shop = s.box(X(208), Y(523), X(299), Y(457))
door = s.box(X(306), .3, X(338), Y(457))
h.face(C, DEEP, H, ups + [flat, shop, door])
for w in ups:
    h.win(w, C, 2, 2, -.13, "stone")
    f.surround("sash", w, .07, 0, .025, False)
    h.lintel("stone", w, .12, .06, .08)
f.box(D, 0, W, Y(329), Y(317), 0, .11)
f.cornice(C, 0, W, Y(205), Y(190), .12, ends=False)
h.parapet(C, H)
h.face(R, 0, Y(432), [flat, shop, door], .02)
f.box(R, 0, W, Y(452), Y(436), .02, .09)
f.cornice(R, 0, W, Y(436), Y(424), .14, ends=False)
for a, b in ((164, 174), (203, 207), (300, 305), (340, 352), (362, 372)):
    f.box(R, X(a), X(b), 0, Y(452), .02, .08, (4,))
h.shopwin(shop, R, 3, R, 2)
x0, y0, x1, _ = shop.bounds
for k in range(3):
    a = x0 + k * (x1 - x0) / 3
    p = s.box(a + .12, .2, a + (x1 - x0) / 3 - .12, y0 - .18)
    f.relief(R, p.difference(p.buffer(-.05, join_style="mitre")), .02, .05, "none")
f.box(R, x0 - .05, x1 + .05, y0 - .09, y0, 0, .1, (4,))
h.door(flat, R, D, .35, frame=R)
h.door(door, R, R, .35, glazed=True, frame=R)
f.box("slate", X(166), X(204), 0, .34, 0, .14)
f.box("slate", X(302), X(346), 0, .29, 0, .14)
for a, b in ((167, 215), (237, 288), (316, 366)):
    plants(h, X(a), X(b), Y(423), .06)
f.beam("iron", (W - .3, Y(345)), (W - .3, Y(420)), .03, .03, .1)
f.box("sash", W - .14, W - .08, Y(405), Y(355), .1, .6)
room(h, .2, W - .2)
h.cafe(2.2, -.9)
h.chimneys(C, H)
h.save()
