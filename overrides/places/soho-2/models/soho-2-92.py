from block import *

B, BR, D, IN = "brick", "brick:red", "sash:dark", "stucco:in"
h = Block("92", BASE | {B: (0x75604e, 0, .9), BR: (0x824636, 0, .9), D: (0x3a3b3d, 0, .6), IN: (0xb89870, 0, .8),
                        "wood": (0x44483c, 0, .8), "lamp": (0xffc060, 0, .4)},
          [(50, 835, 868, 150), (150, 746, 665, 72)])
H, H2 = h.H, h.j["fronts"][1]["height"]
h.j["roofs"] = [dict(h.j["roofs"][0], height=H - 1), {"from_front": 6.0, "to": 35.0, "height": H - 1},
                {"from_front": 35.0, "to": 38.0, "height": 13.0}, {"from_front": 38.0, "to": 60, "height": H2 - .2}]
h.H = 13.3
h.body(B, 3.6, inner=IN, floor="stone")
# The back on Richmond Mews.
h.H = H
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
top_h = Y(200)
wins = [(h.rect(a, b, y0, y1), n) for y0, y1, xs in ((278, 378, ((113, 188, 2), (270, 418, 4), (484, 558, 2), (602, 748, 4))),
                                                     (468, 576, ((110, 186, 2), (270, 426, 4), (495, 572, 2), (622, 780, 4))))
        for a, b, n in xs]
door = s.box(X(100), .05, X(180), Y(730))
shut = [s.box(X(240), .05, X(455), Y(682)), s.box(X(510), .05, X(800), Y(682))]
h.face(B, DEEP, top_h, [w for w, _ in wins] + shut + [door])
for w, n in wins:
    h.win(w, B, n, 2, -.14, None)
    f.relief("iron", s.box(w.bounds[0] - .07, w.bounds[1] - .1, w.bounds[2] + .07, w.bounds[1]), .01, .01, "none")
    f.relief("stone", s.box(w.bounds[0] - .12, w.bounds[3], w.bounds[2] + .12, w.bounds[3] + .32), .03, .03, "none")
f.reveal(B, door, -.8, 0)
f.relief("iron", door, -.8, -.8, "none")
f.relief("stone", s.box(X(82), Y(730), X(198), Y(715)), .08, .08, "none")
for w in shut:
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.2, 0)
    f.relief(D, w, -.2, -.2, "none")
    for k in range(1, 4):
        z = y0 + k * (y1 - y0) / 4
        f.relief("iron", s.box(x0, z, x1, z + .07), -.18, -.18, "none")
    f.box(D, x0, x1, y1, y1 + .45, 0, .06, (4,))
f.box("stone", X(222), X(490), Y(655), Y(620), 0, .09)
h.sign("DE LANE LEA SOUND CENTRE", X(232), X(480), Y(647), Y(628), .095, "iron", .19)
f.relief("stone", s.box(X(495), Y(653), W, Y(624)), .05, .05, "none")
f.box(D, 0, W, top_h - .1, top_h + .25, -.5, .14)
for z in (H - .04,):
    f.box("sash", .2, W - .2, z, z + .05, -.12, -.08)
# The front on Dean Street.
h.H = H2
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = ((200, 297), (298, 426), (456, 590), (627, 686))
up = [(h.rect(a, b, y0, y1), n) for y0, y1, xs in ((155, 265, ((200, 260, 2), (297, 426, 4), (458, 592, 4), (629, 685, 2))),
                                                   (342, 438, ((203, 260, 2), (298, 425, 4), (456, 588, 4), (625, 686, 2))))
      for a, b, n in xs]
h.face(B, 3.6, H2, [w for w, _ in up])
for i, (w, n) in enumerate(up):
    h.win(w, B, n, 2, -.13, None, D)
    if i > 3:
        h.lintel(BR, w, .33, .02, .14)
    else:
        h.lintel(BR, w, .14, .02, .05)
f.box(D, 0, W, Y(140), H2, -.5, .15)
f.relief(D, s.box(0, Y(140) - .2, W, Y(140)), .07, .07, "none")
# Mansard of slate behind a rail.
f.m.hexa("slate", [f.at(0, H2 - .2, -.5), f.at(W, H2 - .2, -.5), f.at(W, H2 - .2, -2.8), f.at(0, H2 - .2, -2.8),
                   f.at(0, 13.4, -1.7), f.at(W, 13.4, -1.7), f.at(W, 13.4, -2.8), f.at(0, 13.4, -2.8)])
f.box("sash", .1, W - .1, H2 + .75, H2 + .8, -.15, -.11)
shop = [s.box(X(205), .05, X(258), Y(555)), s.box(X(300), .9, X(422), Y(545)), s.box(X(508), .05, X(580), Y(532))]
h.face(BR, DEEP, 3.6, shop, .02)
h.door(shop[0], BR, D, .4, -.25, False, D)
h.win(shop[1], BR, 2, 1, -.18, None, "iron", False, "glass")
h.door(shop[2], BR, D, .5, -.25, True, D)
for a, b in ((452, 506), (582, 682)):
    f.box("wood", X(a), X(b), 0, Y(532), .02, .07, (0, 4))
f.box("wood", X(262), X(298), 0, Y(532), 0, .02, (0, 4)) if False else None
f.box(D, X(162), X(724), Y(530), Y(465), .02, .11)
h.sign("75 DEAN STREET", X(560), X(718), Y(526), Y(498), .113, "sash", .19)
h.save()
