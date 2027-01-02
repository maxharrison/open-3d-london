from block import *

C, IN = "stucco", "stucco:in"
h = Block("127", BASE | {C: (0xe4e2da, 0, .85), "stone:trim": (0xcfccc2, 0, .8), IN: (0xd8c4a0, 0, .8), "wood": (0x7a5434, 0, .7),
                         "sash:blue": (0x9fbcc0, .1, .4), "red": (0x6c3a34, 0, .6)}, [(145, 545, 945, 150)])
T = "stone:trim"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(735)
h.body(C, head, inner=IN, floor="wood")
shop = [h.rect(184, 307, 775, 920), h.rect(370, 492, 775, 920)]
tran = [h.rect(184, 307, 740, 768), h.rect(370, 492, 740, 768)]
h.face(C, DEEP, head, shop + tran)
for w in shop:
    h.shopwin(w, C, 2, "iron")
for w in tran:
    h.win(w, C, 2, 1, -.12, None, "sash", False, "sash:blue")
ups = [w for a, b in ((595, 695), (465, 548), (258, 325)) for w in h.wins([(202, 297), (366, 462)], a, b)]
h.face(C, head, H, ups)
h.glaze(ups, C, 2, 2, d=-.2, sill=None)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    f.box(T, x0 - .08, x1 + .08, y0 - .22, y0, 0, .1, (4,))
    f.box("sash", (x0 + x1) / 2 - .06, (x0 + x1) / 2 + .06, y0, y1, -.2, -.08, (0, 1, 4))
# rusticated piers
for a, b in ((146, 182), (312, 368), (498, 545)):
    f.box(C, X(a), X(b), 0, Y(735), 0, .07, (4,))
    for py in range(770, 930, 26):
        f.box(T, X(a), X(b), Y(py + 4), Y(py), .07, .085, (1, 4))
    f.box(T, X(a) - .03, X(b) + (.03 if b < 540 else 0), Y(748), Y(732), 0, .11, (4,))
f.box("stone", 0, W, Y(732), Y(712), 0, .14, (4,))
f.cornice(C, 0, W, Y(420), Y(352), .45, ends=False)
f.box(T, 0, W, Y(450), Y(420), 0, .06, (4,))
f.cornice(C, 0, W, Y(235), Y(185), .35, ends=False)
for a, b in ((146, 185), (315, 362), (480, 545)):
    f.box(C, X(a), X(b), Y(465) + .9, Y(465) + 1.0, 0, .06, (4,))
    f.box(C, X(a), X(b), head + .1, Y(450), 0, .05, (4,))
h.parapet(C, H, T)
f.box("iron", W - .12, W - .02, Y(690), Y(260), 0, .11, (4,))
h.goods(.8, W - .8, (1.5,), ("sash", "red", "wood"), 8)
h.counter(4.6, 6.8, "stone", "wood", -1.6)
# the curved corner, as the plan cuts it
g = h.flat_windows((529432.32, 180984.52), (529434.25, 180983.45), C,
                   [(Y(695), Y(595)), (Y(548), Y(465)), (Y(325), Y(258))], .7)
L = g.length
door = s.box(L / 2 - .6, .05, L / 2 + .6, 2.9)
g.relief("sash", door, .006, .006, "none")
g.relief("glass", door.buffer(-.1, join_style="mitre"), .012, .012, "none")
g.box("iron", L / 2 - .02, L / 2 + .02, .05, 2.9, .012, .03, (4,))
g.relief("sash:blue", s.box(L / 2 - .7, Y(768), L / 2 + .7, Y(740)), .01, .01, "none")
for y0, y1 in ((Y(732), Y(712)), (Y(420), Y(352) - .2), (Y(235), Y(185))):
    g.box(C, 0, L, y0, y1, 0, .12, (4,))
h.save()
