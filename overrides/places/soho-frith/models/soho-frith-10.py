from block_high2 import *

B, C, IN = "brick", "stone:trim", "stucco:in"
G = "sash:green"
h = Block("10", BASE | {B: (0x88513f, 0, .9), C: (0xbdb29c, 0, .85), IN: (0xd8b890, 0, .8), G: (0x454e4c, 0, .6),
                        "wood": (0x6e4428, 0, .7), "gold": (0xe8dcb0, .3, .4), "red": (0xa03028, 0, .6),
                        "green": (0x3c5c30, 0, .8), "lamp": (0xffb860, 0, .4), "sash:yellow": (0xd8b820, 0, .6)},
          [(235, 625, 590, 25)], H=11.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(362)
h.body(B, head, inner=IN, floor="wood", cap=1.5)
up = h.wins([(263, 290), (303, 330), (506, 527), (545, 566)], 140, 200)
low = h.wins([(265, 293), (305, 333), (511, 534), (551, 575)], 282, 356)
shop = [s.box(X(a), .45, X(b), Y(c)) for a, b, c in ((371, 405, 428), (411, 458, 428), (466, 495, 428), (508, 540, 440))]
door = s.box(X(268), .05, X(338), Y(435))
yellow = s.box(X(560), .05, X(603), Y(462))
h.face(B, DEEP, H, up + low + shop + [door, yellow])
h.glaze(up, B, 1, 2, sill=C)
h.glaze(low, B, 1, 2, sill=C)
for w in up + low:
    x0, y0, x1, y1 = w.bounds
    h.lintel(C, w, .16, .07)
    f.box("glass", x0, x1, y1 + .24, y1 + .62, .004, .012, (4,))
    f.box(C, x0 - .1, x1 + .1, y1 + .62, y1 + .74, 0, .09, (4,))
    for a in (x0 - .14, x1 + .04):
        f.box(C, a, a + .1, y0, y1 + .62, 0, .06, (4,))
# Quoins in stone.
for a, b in ((238, 252), (343, 357), (488, 502), (585, 600)):
    for py in range(110, 350, 48):
        if not 245 < py < 270:
            f.box(C, X(a), X(b), Y(py + 10), Y(py), 0, .025, (4,))
# The curved bay of the two upper floors: a shallow bow within the front.
bx = [X(p) for p in (357, 392, 448, 485)]
dep = [.01, .12, .12, .01]
for (sa, da), (sb, db) in zip(zip(bx, dep), zip(bx[1:], dep[1:])):
    p, q = f.at(sa, 0, da), f.at(sb, 0, db)
    g = Front(h.m, (p[0], -p[2]), (q[0], -q[2]), inside=h.mid)
    L = g.length
    for py0, py1 in ((135, 195), (272, 350)):
        w = s.box(.08, Y(py1), L - .08, Y(py0))
        g.relief("glass", w, .004, .004, "none")
        g.surround(C, w, .08, 0, .03, False)
        for a in [.08, L / 2, L - .08]:
            g.box("sash", a - .022, a + .022, Y(py1), Y(py0), 0, .025, (4,))
        g.box("sash", .08, L - .08, Y(py0) - (Y(py0) - Y(py1)) * .35 - .025, Y(py0) - (Y(py0) - Y(py1)) * .35, 0, .02, (4,))
        g.box(C, 0, L, Y(py0) + .08, Y(py0) + .22, 0, .05)
    for py0, py1 in ((92, 135), (207, 262)):
        g.box(C, 0, L, Y(py1), Y(py0), 0, .02, (4,))
    for py in (88, 232):
        g.box(C, 0, L, Y(py), Y(py) + .14, 0, .07)
for a, b in ((238, 357), (485, 615)):
    for py in (88, 245):
        f.cornice(C, X(a), X(b), Y(py), Y(py) + .2, .14, ends=False)
f.box("stone", 0, W, H - .05, H + .08, -.5, .06)
for a, b in ((242, 300), (530, 600)):
    f.box(B, X(a), X(b), H + .08, H + .45, -.45, -.05)
    f.box(C, X(a) - .05, X(b) + .05, H + .45, H + .53, -.5, 0)
f.box("iron", X(244), X(249), Y(390), Y(100), 0, .08)
# Ground floor: green shopfront, porch and yellow door.
h.face(G, 0, Y(350), shop + [door, yellow], .02)
f.cornice(G, 0, W, Y(362), Y(345), .14, ends=False)
h.sign("CAY TRE", X(405), X(488), Y(391), Y(372), .045, "gold", .13)
for w in shop:
    h.shopwin(w, G, 2, G, 2)
    x0, y0, x1, y1 = w.bounds
    f.box(G, x0 - .05, x1 + .05, .12, y0 - .06, .02, .05, (4,))
    for a in (x0 - .1, x1 + .02):
        f.box(G, a, a + .08, 0, y1, .02, .08, (4,))
h.door(door, G, G, .55, -.45, True, G)
h.door(yellow, G, "sash:yellow", .4, -.2, True, "sash:yellow")
for a, b in ((258, 378), (548, 620)):
    f.box(G, X(a), X(b) - .02, Y(428), Y(405), 0, .7)
    f.cornice(G, X(a), X(b) - .02, Y(405), Y(396), .7, ends=True)
    for c in (X(a) + .08, X(b) - .14):
        f.box(G, c - .06, c + .06, 0, Y(428), 0, .1)
h.lamp(598, 450, "lamp")
f.box("wood", X(383), X(413), Y(535), Y(500), .1, .14)
f.box("sash", X(387), X(409), Y(531), Y(505), .14, .148)
# Railing and flower boxes.
f.railing("iron", X(345), X(605), 0, Y(530), .13, .16)
h.pots(X(455), X(600), Y(548), 6, .09)
for k in range(5):
    f.bump("red", X(460 + k * 30), Y(538) + .03 * (k % 2), .07, .16, .04)
# Inside.
for k, c in enumerate((3.4, 6.2)):
    h.cafe(c, -.9 - .5 * (k % 2))
h.counter(.5, 2.6)
h.goods(.5, 3.0, (1.5, 2.0), ("wood", "gold", "red", "green"), 5)
h.lights(.6, W - .5, 2.35, -.7, 5)
h.save()
