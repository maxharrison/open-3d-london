from mine_h1 import *

B, G = "brick", "stucco:grey"
h = Block("20", BASE | {B: (0x7a654a, 0, .9), G: (0xb4b7b6, 0, .8), "stucco:in": (0xd8d4cc, 0, .8), "green": (0x2f5230, 0, .8),
                        "wood": (0x6a442c, 0, .7), "lamp": (0xffb050, 0, .4), "brick:dark": (0x5e4a38, 0, .9)}, [(108, 405, 828, 205)], 14.4)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
head = Y(699)
h.body(B, head, inner="stucco:in", floor="wood", cap=0)
xs = ((123, 178), (215, 265), (308, 362))
ups = [w for a, b in ((276, 343), (394, 487), (545, 615)) for w in h.wins(xs, a, b)]
h.face(B, Y(660), H, ups)
for w in ups:
    h.win(w, B, 2, 2, -.12, "stone")
    f.surround("sash", w, .07, -.02, .02, False)
    x0, _, x1, y1 = w.bounds
    if y1 < Y(500):
        f.box("brick:dark", x0 - .1, x1 + .1, y1 + .07, y1 + .3, 0, .025, (4,))
dots(h, [(111, 372), (195, 372), (288, 372), (380, 368), (111, 515), (195, 515), (288, 515), (380, 510)], r=5)
f.box("stone", 0, W, H, H + .1, -.4, .06)
f.box("iron", X(112), X(118), 2.6, H - .3, 0, .07)
w1, w2 = h.rect(153, 227, 704, 803), h.rect(286, 360, 704, 803)
door = h.rect(234, 280, 705, 826)
h.face(G, 0, Y(660), [w1, w2, door], .03)
h.door(door, G, G, .35, -.25, True, G)
h.shopwin(w1, G, 1, G)
h.shopwin(w2, G, 1, G)
f.cornice(G, 0, W, Y(668), Y(654), .14, ends=False)
h.sign("ALOHAS", X(222), X(295), Y(691), Y(673), .05, "iron", .22)
for a in (153, 286):
    box(h, G, a + 6, a + 68, 810, 822, .03, .05)
box(h, "iron", 377, 398, 662, 695, .03, .12)
for a, b in ((120, 172), (212, 265), (308, 364)):
    green(h, a, b, Y(645), .06, .45)
for a in (188, 285, 398):
    box(h, "lamp", a - 5, a + 5, 632, 640, .03, .1)
h.counter(3.6, 5.0, "stone", "wood", -1.9)
h.goods(1.3, 4.9, (1.2, 1.8), ("wood", "sash", "iron"), 6)
h.cafe(X(190), -.9)
h.lights(1.2, 5.0, 2.7, -1.0, 3)
h.save()
