from common_low1 import *

C, Yl, IN = "stucco", "stucco:yellow", "stucco:in"
h = House("22", BASE | {C: (0xeeece6, 0, .85), Yl: (0xd9a62e, 0, .6), IN: (0xead9b8, 0, .8), "brick": (0x9a7a52, 0, .9),
                        "wood": (0x9a6a30, 0, .6), "red": (0xa82a1e, 0, .6), "pot": (0xb06a40, 0, .8)}, (150, 420, 750, 105, None))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.j["fronts"][0]["height"]
head = Y(543)
h.shell(C, head, H, inner=IN, floor="wood")
wins = []
for xs, y0, y1, hood in ((((165, 201), (240, 280), (328, 366)), 168, 236, False), (((165, 204), (240, 282), (330, 370)), 297, 374, True), (((169, 208), (247, 286), (333, 373)), 450, 535, True)):
    for i, (a, b) in enumerate(xs):
        w = h.rect(a, b, y0, y1)
        wins.append(w)
        h.win(w, C, 2, 4 if y0 > 250 else 2, sill="stone", split=y0 > 250)
        x0, h0, x1, h1 = w.bounds
        if hood:
            f.gable("stone", x0 - .07, x1 + .07, h1 + .02, .15, 0, .06)
        # Casements that stand open.
        if y0 < 250 or (y0 > 400 and i):
            for x, turn in ((x0, -1), (x1, 1)):
                leaf = [f.at(x, h0, -.08), f.at(x - turn * .12, h0, .14), f.at(x - turn * .12, h1, .14), f.at(x, h1, -.08)]
                for order in ((0, 1, 2, 3), (3, 2, 1, 0)):
                    a, b, c, d = (leaf[q] for q in order)
                    f.m.add("sash", [[a, b, c], [a, c, d]])
h.face(C, head, H, wins)
h.parapet(C, H, C)
# Downpipe.
f.box("iron", X(403), X(409), Y(515), Y(140), 0, .1)
f.box("iron", X(399), X(413), Y(145), Y(132), 0, .14)
f.box("iron", X(403), W, Y(527), Y(515), 0, .12)
# The board with its raised border.
bh = Y(597)
f.box(Yl, 0, W, bh, head, -.25, .07)
f.box(Yl, 0, W, head, head + .07, -.05, .13)
p = h.rect(168, 400, 552, 590)
f.relief(Yl, p.difference(p.buffer(-.05, join_style="mitre")), .07, .095)
h.sign("TANGRA", X(315), X(388), Y(581), Y(564), .072, "red", .24)
f.box("red", X(150), X(163), Y(580), Y(553), .07, .14)
f.box("sash", X(402), X(414), Y(582), Y(568), .07, .14)
# The shop: two doors and timber windows.
d1 = s.box(X(172), .05, X(214), 2.55)
w1 = s.box(X(222), .8, X(268), 2.55)
d2 = s.box(X(272), .05, X(318), 2.55)
w2 = s.box(X(328), .8, X(397), 2.55)
h.face(Yl, DEEP, bh, [d1, w1, d2, w2])
h.door(d1, Yl, "wood", .4, frame="wood", knob="stone")
h.door(d2, Yl, "wood", .4, glazed=True, frame="wood", knob="stone")
h.win(w1, Yl, 2, 3, -.14, None, "wood", False, "clear")
h.win(w2, Yl, 3, 2, -.14, None, "wood", False, "clear")
for w in (w1, w2):
    x0, _, x1, _ = w.bounds
    q = s.box(x0 + .05, .15, x1 - .05, .68)
    f.relief("wood", q.difference(q.buffer(-.05, join_style="mitre")), 0, .035)
    f.box("wood", x0 - .05, x1 + .05, .74, .8, -.1, .08)
h.awning(Yl, X(155), X(405), Y(598), Y(628), 1.0)
h.sign("TANGRA", X(240), X(320), Y(628) - .15, Y(628) - .03, 1.002, "red")
f.box("iron", X(405), X(422), 1.0, 1.7, .01, .09)
f.box("sash", X(153), X(166), 1.5, 2.1, 0, .05)
# Inside.
h.goods(1.4, 5.1, (1.6,), ("red", "sash", "wood", "brick"), 5)
for c, d in ((1.5, -1.0), (4.3, -1.0)):
    h.table(c, d)
for x in (1.5, 2.9, 4.3):
    f.lathe("red", x, -1.2, [(0, 2.15), (.18, 2.35), (0, 2.6)], 4)
    f.box("iron", x - .01, x + .01, 2.6, head, -1.21, -1.19, (0, 1))
h.j["chimneys"] = h.j["chimneys"][:2]
h.chimneys("brick", H)
h.save()
