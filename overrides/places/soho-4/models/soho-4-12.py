from mine_h1 import *

C, K = "stucco", "stucco:black"
h = Block("12", BASE | {C: (0xdcd8c8, 0, .85), K: (0x1b1e1f, 0, .6), "stucco:in": (0xe8dcc0, 0, .8), "green": (0x2f5230, 0, .8),
                        "gold": (0xd8c060, .3, .4), "wood": (0x8a6a44, 0, .7), "lamp": (0xfff0c8, 0, .4)}, [(149, 477, 775, 145)], 13.4)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(617)
h.body(C, head, inner="stucco:in", floor="wood", cap=0)
top, low = h.rect(228, 418, 255, 346), h.rect(228, 416, 437, 543)
h.face(C, Y(575), H, [top, low])
h.win(top, C, 5, 1, -.2, "stone", glass="glass")
h.win(low, C, 5, 1, -.2, None)
for w, py in ((top, 283), (low, 465)):
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, Y(py) - .035, Y(py) + .035, -.2, -.16)
    f.box("stone", x0 - .15, x1 + .15, y1, y1 + .16, 0, .05, (4,))
box(h, C, 149, 477, 182, 188, 0, .04, (4,))
box(h, "stone", 149, 477, 143, 152, -.4, .06)
h.prism("slate", h.slab(1.5, 8), H - .1, H + .75)
f.box("sash", 1.6, W - .9, H + .15, H + .55, -1.5, -1.46, (4,))
dots(h, [(158, 385), (255, 385), (355, 385), (449, 385)], r=3)
f.box("iron", X(462), X(468), 2.5, Y(172), 0, .08)
box(h, "iron", 456, 474, 168, 192, 0, .12)
door = h.rect(178, 262, 622, 772)
win = h.rect(272, 385, 618, 745)
door2 = h.rect(392, 434, 620, 772)
h.face(K, 0, Y(575), [door, win, door2], .02)
h.door(door, K, K, .35, -.35, False, K)
h.door(door2, K, K, .35, -.2, True, "iron")
h.shopwin(win, K, 2, "iron")
green(h, 150, 444, Y(578), .07, .6)
h.sign("EMIN", X(330), X(375), Y(594), Y(583), .05, "gold", .18)
h.sign("PAUL", X(330), X(375), Y(607), Y(596), .05, "gold", .18)
box(h, "lamp", 276, 286, 648, 745, -.2, -.17)
for a, c in ((335, "gold"), (351, "sash"), (367, "gold")):
    box(h, c, a, a + 12, 672, 728, -.75, -.7)
box(h, "iron", 328, 384, 668, 671, -.75, -.7)
h.goods(1.4, 3.8, (1.0, 1.6), ("wood", "sash", "gold"), 5)
h.lights(2.0, 5.5, 2.75, -.8, 3)
h.chimneys(C, H)
h.save()
