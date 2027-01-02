from block import *

B, C, R, G = "brick", "stone", "brick:brown", "stucco:green"
h = Block("48", BASE | {B: (0x94856a, 0, .9), R: (0x74483a, 0, .9), C: (0xb9ae98, 0, .8), G: (0x5f7040, 0, .7),
                        "sash:dark": (0x1b1c1e, 0, .6), "sash:pink": (0xf0508c, 0, .5), "in": (0xd8c4a4, 0, .8), "wood": (0x8a5a34, 0, .7), "lamp": (0xffd8a0, 0, .4)}, [(141, 376, 695, 62)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(558)
h.body(B, head)
rows = [(420, 497), (283, 362), (138, 216)]
ups = [h.wins([(199, 235), (286, 324)], a, b) for a, b in rows]
h.face(B, head, H, sum(ups, []))
for row in ups:
    for w in row:
        h.win(w, B, 2, 2, -.15)
        x0, y0, x1, y1 = w.bounds
        f.relief(R, s.Polygon([(x0 - .22, y1), (x1 + .22, y1), (x1 + .22, y1 + .22), ((x0 + x1) / 2, y1 + .46), (x0 - .22, y1 + .22)]), 0, .035)
for a, _ in rows:
    f.box(R, 0, W, Y(a + 15), Y(a + 15) + .13, 0, .025, (4,))
for py in (447, 305, 165):
    h.band(R, py, .11, .03)
for px in (160, 178, 252, 262, 345):
    f.box(R, X(px), X(px) + .22, Y(465), Y(465) + .12, 0, .02, (4,))
h.band(R, 95, .16, .06)
f.cornice(C, 0, W, Y(82), Y(64), .16, ends=False)
h.parapet(B, H, "sash:dark")
shop = s.box(X(160), .45, X(214), Y(585))
door = s.box(X(220), .04, X(257), Y(585))
win = s.box(X(262), .45, X(318), Y(585))
flat = s.box(X(333), .04, X(369), Y(590))
h.face(G, DEEP, head, [shop, door, win, flat], s1=X(330))
f.relief("sash:dark", s.box(X(330), 0, W, head).difference(flat), .004, .004, "none")
h.shopwin(shop, G, 1, G)
h.shopwin(win, G, 1, G)
h.door(door, G, G, .35, -.22, True, G)
h.door(flat, "sash:dark", "sash:dark", .4, -.2, False, "sash:dark")
for a in (142, 320):
    f.box(G, X(a), X(a + 12), 0, Y(552), 0, .09)
f.box(G, X(144), X(330), Y(557), Y(527), 0, .1)
f.box(G, X(141), X(334), Y(527), Y(520), 0, .14)
h.sign("SIMPLYRELAX", X(172), X(306), Y(551), Y(533), .11, "sash:dark", .17)
h.sign("MASSAGE", X(163), X(211), Y(604), Y(593), -.13, "sash:pink", .18)
f.box("sash", X(272), X(312), Y(640), Y(595), -.155, -.15, (0, 1, 2, 3, 5))
h.cafe(X(190), -1.2)
h.counter(X(262), X(318), "stone", G, -1.9)
h.lights(.6, W - .6, 2.4, -.8, 3)
h.chimneys(B, H)
h.save()
