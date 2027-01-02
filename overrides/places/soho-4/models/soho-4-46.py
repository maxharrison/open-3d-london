from block import *

C, D, G, IN = "stucco", "stucco:dark", "sash:green", "stucco:in"
h = Block("46", BASE | {C: (0x51585a, 0, .85), D: (0x3a4143, 0, .8), G: (0x1f3128, 0, .6), IN: (0xc8a672, 0, .8),
                        "wood": (0x7a5030, 0, .7), "lamp": (0xffbc55, 0, .4), "sash:red": (0x9c2c26, 0, .6),
                        "slate:awning": (0x3c3f40, 0, .8)}, [(130, 392, 715, 130)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(530)
h.body(C, head, inner=IN, floor="wood")
cols = [(188, 233), (289, 334)]
top, mid, low = h.wins(cols, 192, 246), h.wins(cols, 296, 379), h.wins(cols, 432, 521)
h.face(C, head, H, top + mid + low)
for row in (top, mid, low):
    for w in row:
        h.win(w, C, 2, 2, -.16, None, D)
        f.surround(D, w, .1, 0, .045, False)
        x0, y0, x1, y1 = w.bounds
        f.box(D, x0 - .18, x1 + .18, y0 - .12, y0, -.05, .1, (0, 4))
        # leaded diamonds
        if row is not low:
            for k in (-1, 0, 1):
                m = (x0 + x1) / 2 + k * (x1 - x0) / 4
                for sgn in (-1, 1):
                    line(f, "iron", (m - sgn * .1, y0 + .08), (m + sgn * .1, y0 + (y1 - y0) * .62), .012, -.135)
for w in low:
    x0, _, x1, y1 = w.bounds
    f.box(D, x0 - .25, x1 + .25, y1 + .2, y1 + .34, 0, .12, (4,))
f.box(D, 0, W, Y(178), Y(162), 0, .08, (4,))
f.cornice(D, 0, W, Y(162), H, .3, ends=False)
h.parapet(C, H, D)
# The big hanging lantern
c = X(222)
f.box("iron", c - .03, c + .03, Y(492), Y(410), 0, .06)
f.beam("iron", (c, Y(412)), (c, Y(452)), .05, .05, .5)
f.box("iron", c - .025, c + .025, Y(414), Y(408), 0, .5)
f.lathe("lamp", c, .45, [(.1, Y(505)), (.28, Y(470))], 6)
f.lathe("iron", c, .45, [(.33, Y(470)), (.05, Y(447))], 6)
f.lathe("iron", c, .45, [(.02, Y(512)), (.11, Y(505))], 6)
f.box("sash:red", X(144), X(160), Y(516), Y(498), 0, .09)
# Shop
d1 = s.box(X(146), .05, X(190), Y(605))
win = s.box(X(204), Y(688), X(340), Y(598))
d2 = s.box(X(345), .05, X(378), Y(600))
h.face(G, DEEP, head, [d1, win, d2], .02)
f.box(G, X(130), X(392), Y(561), head, .02, .08, (4,))
h.sign("HONEST", X(225), X(300), Y(548), Y(533), .095, "sash", .17)
h.sign("BURGERS", X(225), X(300), Y(560), Y(550), .095, "lamp", .14)
h.awning("slate:awning", .02, W - .02, Y(563), Y(588), .65, .1)
f.box("lamp", .05, W - .05, Y(588) - .13, Y(588) - .1, .62, .66)
h.door(d1, G, G, .35, -.25, False, G)
h.door(d2, G, G, .35, -.3, True, G)
h.win(win, G, 3, 1, -.14, None, G, False, "clear")
x0, y0, x1, y1 = win.bounds
f.box(G, x0, x1, .12, y0 - .1, .02, .06, (0, 4))
f.box("lamp", x1 - .9, x1 - .25, 1.25, 1.55, -.3, -.27, (4,))
h.cafe(x0 + .7, -.8)
h.cafe(x0 + 2.0, -1.0)
h.counter(1.4, W - .8, "wood", G)
h.goods(1.0, W - .6, (1.7,), ("wood", "sash", "sash:red"), 9)
h.lights(1.0, W - .6, 2.4, -1.0, 4)
h.chimneys(C, H)
h.save()
