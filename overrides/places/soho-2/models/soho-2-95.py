from block import *

B, C, D, IN = "brick", "stucco", "sash:dark", "stucco:in"
h = Block("95", BASE | {B: (0x9a5440, 0, .9), C: (0xdcd8cc, 0, .85), D: (0x243430, 0, .6), IN: (0xa87c50, 0, .8),
                        "wood": (0x6e4428, 0, .7), "lamp": (0xffc060, 0, .4), "green": (0x1f4c3a, 0, .7)}, [(252, 590, 1060, 40)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(40)
EAVE = Y(262)
head = Y(880)
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": EAVE - .1}]
h.shell(B, head, EAVE, inner=IN, floor="wood")
# A pitched roof behind the gable.
ridge = H - .7
f.m.hexa("slate", [f.at(.15, EAVE - .15, -.5), f.at(W - .15, EAVE - .15, -.5), f.at(W - .15, EAVE - .15, -12), f.at(.15, EAVE - .15, -12),
                   f.at(W / 2 - .2, ridge, -.5), f.at(W / 2 + .2, ridge, -.5), f.at(W / 2 + .2, ridge, -12), f.at(W / 2 - .2, ridge, -12)])
cols = ((293, 350), (387, 446), (483, 540))
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((356, 456), (546, 640)) for a, b in cols]
h.face(B, Y(660), EAVE, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 2, -.14, "stone")
    f.relief(C, s.box((x0 + x1) / 2 - .1, y1 - .05, (x0 + x1) / 2 + .1, y1 + .4), .08, .08, "none")
for a, b in cols:
    c, r = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2 + .12
    half = s.Point(c, Y(502)).buffer(r, quad_segs=3).intersection(s.box(0, Y(502), W, 99))
    f.relief(C, half, .03, .03, "all")
    f.relief("stone", half.difference(half.buffer(-.12)).intersection(s.box(0, Y(502) + .05, W, 99)), .06, .06, "all")
    f.box(C, c - r, c + r, Y(525), Y(502), 0, .07, (4,))
for a in (266, 364, 462, 564):
    f.box(C, X(a), X(a + 17), Y(660), Y(308), 0, .07, (0, 4))
    f.box(C, X(a) - .04, X(a + 17) + .04, Y(480), Y(462), 0, .11, (4,))
    f.box("stone", X(a) - .02, X(a + 17) + .02, Y(600), Y(560), .07, .12, (4,))
f.cornice(C, 0, W, Y(305), Y(265), .15, ends=False)
# The Dutch gable: curved shoulders, a window and a cap.
gw = h.rect(392, 452, 150, 258)
right = [(590, 262), (572, 255), (568, 215), (545, 195), (515, 175), (500, 140), (497, 72)]
left = [(345, 72), (342, 140), (325, 175), (296, 195), (272, 215), (268, 255), (252, 262)]
gable = s.Polygon([(X(a), Y(b)) for a, b in right + left])
f.relief(B, gable.difference(gw), 0, 0, "none")
f.relief(B, gable, -.4, 0, "all", False)
for side in (right, left):
    for p, q in zip(side, side[1:]):
        f.beam("stone", (X(p[0]), Y(p[1])), (X(q[0]), Y(q[1])), .16, .2, 0)
h.win(gw, B, 2, 2, -.14, "stone")
f.box(C, X(415), X(430), Y(150), Y(105), 0, .09, (4,))
for a in (370, 462):
    f.box(C, X(a), X(a + 15), Y(262), Y(75), 0, .08, (4,))
f.box(C, X(338), X(505), Y(75), Y(55), -.4, .1)
f.gable(C, X(346), X(498), Y(55), H - Y(55), -.4, .08, True)
for a in (258, 570):
    f.box(C, X(a), X(a + 16), EAVE, Y(218), -.2, .08)
    f.lathe("stone", X(a + 8), -.06, [(.14, Y(218)), (.02, Y(160))], 4)
# Cream stone below, with the wide arched window.
x0, x1 = X(294), X(532)
bow = s.Polygon([(x0, Y(848)), (x1, Y(848))] + [(x1 - (x1 - x0) * k / 8, Y(748) + (Y(718) - Y(748)) * (1 - (k / 4 - 1) ** 2)) for k in range(9)])
h.face(C, head, Y(660), [bow])
h.win(bow, C, 9, 3, -.18, None, "sash", False)
for a in (372, 454):
    f.box(C, X(a) - .08, X(a) + .08, Y(848), Y(722), -.18, -.08, (0, 1, 4))
f.relief("stone", bow.buffer(.16).difference(bow).intersection(s.box(0, Y(750), W, 99)), .05, .05, "all")
f.cornice(C, 0, W, Y(684), Y(656), .15, ends=False)
f.box(C, 0, W, Y(875), Y(855), 0, .1)
for a in (262, 555):
    f.lathe("stone", X(a), .05, [(.05, Y(905)), (.22, Y(868)), (.12, Y(848))], 5)
shop = s.box(X(292), .55, X(532), Y(900))
h.face(C, DEEP, head, [shop], .03)
h.win(shop, C, 4, 2, -.16, None, D, False, "clear")
f.box(D, shop.bounds[0], shop.bounds[2], .05, .55, -.16, .0, (0, 4))
door = s.box(X(385), .05, X(440), Y(925))
f.relief(D, door.difference(door.buffer(-.09, join_style="mitre")), -.14, -.12)
for a in (325, 500):
    f.lathe("green", X(a), .1, [(.75, Y(965)), (.04, Y(935))], 6)
for a, b in ((256, 372), (455, 580)):
    f.box("iron", X(a), X(b), .95, 1.0, .09, .13)
    for k in range(3):
        c = X(a) + k * (X(b) - X(a)) / 2
        f.relief("iron", s.box(c - .015, 0, c + .015, 1.1), .11, .11, "none")
h.save()
