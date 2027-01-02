from block import *

B, R, IN = "brick", "brick:red", "stucco:in"
D = "sash:dark"
h = Block("155", BASE | {B: (0x766046, 0, .9), R: (0x8c4630, 0, .9), IN: (0xa89070, 0, .8), D: (0x18191b, 0, .5), "wood": (0x6e4428, 0, .7),
                         "stucco": (0xd8d6ce, 0, .85), "lamp": (0xffc060, 0, .4)}, [(150, 355, 900, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(728)
h.body(B, head, inner=IN, floor="wood")
narrow = [h.rect(a, b, y0, y1) for a, b, y0, y1 in ((171, 199, 617, 681), (182, 210, 473, 524), (192, 219, 338, 379))]
wide = [h.rect(a, b, y0, y1) for a, b, y0, y1 in ((232, 290, 617, 694), (240, 299, 474, 537), (249, 308, 337, 387), (262, 320, 165, 222))]
h.face(B, head, H, narrow + wide)
for w, cols in [(w, 2) for w in narrow] + [(w, 4) for w in wide]:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, cols, 3, -.14, "stone")
    f.relief(R, s.Polygon([(x0 - .08, y1), (x0 - .14, y1 + .22), ((x0 + x1) / 2, y1 + .32), (x1 + .14, y1 + .22), (x1 + .08, y1), ((x0 + x1) / 2, y1 + .08)]), .012, .012, "none")
f.box("stucco", X(188), W, Y(295), Y(258), 0, .05, (4,))
f.box(B, X(314), W, head, H, 0, .14, (0, 4))
f.box("stucco", X(314), W, Y(295), Y(258), .14, .17, (4,))
f.box("sash", X(196), X(201), Y(240), H, 0, .09)
h.parapet(B, H, D)
f.box("stucco", X(236), X(244), Y(322), Y(298), 0, .12)
# The black shop front: its board shows no name.
door = s.box(X(163), .08, X(206), Y(768))
win = s.box(X(212), Y(858), X(314), Y(765))
h.face(D, DEEP, head, [door, win], .03)
h.door(door, D, D, .4, -.22, True, D)
h.shopwin(win, D, 3, D, 2)
f.box(D, 0, W, Y(760), head, 0, .12)
for a in (150, 318, 345):
    f.box(D, X(a), min(X(a + 10), W), 0, Y(760), .03, .11, (0, 4))
for a, b in ((214, 260), (266, 312)):
    p = s.box(X(a), Y(892), X(b), Y(864))
    f.relief(D, p.difference(p.buffer(-.05, join_style="mitre")), .06, .06, "none")
f.box("wood", X(326), X(345), Y(868), Y(806), .03, .06)
h.cafe(2.2, -.8)
h.goods(1.1, W - .6, (1.5,), ("sash", "wood", "stone"), 4)
h.lights(.8, W - .8, 2.35, -1.0, 2)
h.save()
