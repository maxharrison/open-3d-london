from util_h7 import *

C, S, IN = "stucco", "stone", "stucco:in"
h = Block("128", BASE | {C: (0xcbcac2, 0, .85), IN: (0xa8805c, 0, .8), "sash:dark": (0x4a5052, 0, .6), "red": (0xa42b28, 0, .7),
                         "wood": (0x5a2224, 0, .7), "sash:tan": (0xb89870, 0, .7), "lamp": (0xffb048, 0, .4)},
          [(235, 1362, 600, 0)], 14.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
D = "sash:dark"
head = Y(445)
h.body(C, head, inner=IN, floor="wood", cap=6)
cols = [(407, 528), (570, 691), (733, 856), (898, 1019), (1062, 1183)]
ends = [(309, 353), (1240, 1285)]
ups = [(h.rect(a, b, y0, y1), n) for y0, y1 in ((60, 134), (190, 265)) for (a, b), n in [(c, 7) for c in cols] + [(e, 3) for e in ends]]
mid = [h.rect(a, b, 322, 405) for a, b in ((405, 525), (570, 693), (733, 855), (897, 1019), (1062, 1190))]
side = [s.box(X(275), .1, X(348), Y(315)), h.rect(1253, 1312, 315, 420)]
shop = [s.box(X(a), .6, X(b), Y(460)) for a, b in ((385, 525), (560, 700), (725, 775), (815, 945), (965, 1115), (1135, 1255))]
h.face(C, DEEP, H, [w for w, _ in ups] + mid + side + shop)
for w, n in ups:
    x0, y0, x1, y1 = w.bounds
    f.reveal(D, w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.relief(D, w.difference(w.buffer(-.06, join_style="mitre")), -.115, -.115, "none")
    for k in range(1, n):
        x = x0 + k * (x1 - x0) / n
        f.relief(D, s.box(x - .025, y0, x + .025, y1), -.115, -.115, "none")
    f.relief(D, s.box(x0, y0 + (y1 - y0) * .33, x1, y0 + (y1 - y0) * .33 + .04), -.115, -.115, "none")
for w in mid:
    f.reveal(C, w, -.2, 0)
    f.relief("glass", w, -.2, -.2, "none")
    for k in range(5):
        x = w.bounds[0] + k * (w.bounds[2] - w.bounds[0] - .06) / 4
        f.relief(D, s.box(x, w.bounds[1], x + .06, w.bounds[3]), -.17, -.17, "none")
    x0, y0, x1, _ = w.bounds
    f.box(D, x0, x1, y0 + .55, y0 + .6, .03, .07, (4,))
    for k in range(1, 6):
        f.relief(D, s.box(x0 + k * (x1 - x0) / 6 - .02, y0, x0 + k * (x1 - x0) / 6 + .02, y0 + .55), .05, .05, "none")
for a in (543, 710, 878, 1047):
    f.box(S, X(a - 13), X(a + 13), Y(440), Y(318), 0, .12, (4,))
f.box(D, X(388), X(1203), Y(312), Y(295), 0, .14)
for a, b in ((235, 390), (1200, 1362)):
    f.box(S, X(a), X(b), Y(282), Y(270), 0, .14)
f.box(S, X(260), X(360), Y(318), Y(303), 0, .09)
h.door(side[0], C, D, .8, frame=S)
h.win(side[1], C, 2, 2, -.25, None, D, False)
for py in (136, 267):
    f.box(S, X(300), X(1292), Y(py) - .08, Y(py), 0, .05, (4,))
# The great cornice.
f.box(S, 0, W, Y(46), Y(32), 0, .08, (4,))
f.cornice(S, 0, W, Y(28), Y(12), .14, ends=False)
f.box(S, 0, W, Y(12), H, 0, .04, (4,))
h.parapet(C, H)
# The two boards.
for a, b, name in ((380, 525, "wood"), (528, 553, S), (555, 697, "wood"), (723, 775, "wood"), (790, 868, "red"), (895, 1037, "wood"),
                   (1064, 1200, "red")):
    f.box(name if name != "wood" else "wood", X(a), X(b), Y(440), Y(412), 0, .09)
h.sign("THE GANTON ARMS", X(560), X(693), Y(434), Y(418), .1, "sash", .17)
h.sign("VAGABOND", X(900), X(1033), Y(437), Y(416), .1, "sash", .17)
f.box("lamp", X(385), X(695), Y(411), Y(408), .09, .13, (4,))
for a in (378, 540, 708, 878, 1048, 1205):
    f.box(S, X(a - 12), X(a + 12), 0, Y(408), 0, .1, (4,))
for w in shop:
    h.shopwin(w, C, 1, D)
    x0, _, x1, _ = w.bounds
    f.box(D, x0, x1, 0, .6, 0, .04, (4,))
h.awning("red", .1, X(395), Y(462), Y(492), 1.1, .25)
h.awning("red", X(398), X(776), Y(440), Y(478), 1.5, .45)
for a, b in ((792, 945), (965, 1135), (1150, 1300)):
    h.awning("sash:tan", X(a), min(X(b), W), Y(443), Y(462), 1.2, .32)
h.goods(X(420), X(680), (1.6,), ("sash", "red", "sash:tan", "lamp"), 7)
h.save()
