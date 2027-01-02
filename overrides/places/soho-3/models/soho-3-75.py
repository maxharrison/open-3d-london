from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "iron"
N = "sash:navy"
h = Block("75", BASE | {B: (0x754438, 0, .9), IN: (0xb89470, 0, .8), "wood": (0x6a4426, 0, .7), N: (0x2b2c36, 0, .6),
                        "lamp": (0xffc060, 0, .4), "brick:dark": (0x57332b, 0, .9)}, [(120, 437, 785, 110)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(565)
h.body(B, head, inner=IN, floor="wood")
rows = [(470, 552), (312, 394), (188, 266)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((168, 258), (273, 368))]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 3, 2, -.16, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0 + .02, x1 - .02, y0 + (y1 - y0) * .62, y0 + (y1 - y0) * .62 + .05, -.14, -.1, (4,))
for y0, y1 in rows:
    f.box(S, X(163), X(372), Y(y0), Y(y0 - 18), 0, .07)
    f.box(S, X(258), X(273), Y(y1), Y(y0), -.14, .05)
    f.box(S, X(163), X(372), Y(y1 + 10), Y(y1), -.05, .1)
for py in (440, 420, 283, 268):
    h.band("brick:dark" if py in (420, 268) else B, py, .1, .09)
for a, b in ((122, 160), (378, 424)):
    f.box(B, X(a), X(b), head, Y(160), 0, .07)
    for py in (440, 283, 165):
        f.box(S, X(a) - .04, X(b) + .04, Y(py + 7), Y(py - 7), 0, .13)
f.cornice(S, 0, W, Y(172), Y(148), .15, ends=False)
# The shaped gable with its date panel between two stumps.
g = s.Polygon([(0, Y(150)), (W, Y(150)), (W, Y(112)), (X(385), Y(105)), (X(335), Y(72)), (X(228), Y(82)), (X(180), Y(118)), (0, Y(135))])
f.relief(B, g, -.4, 0)
for a, b in (((120, 135), (180, 118)), ((180, 118), (228, 82)), ((228, 82), (335, 72)), ((335, 72), (390, 106)), ((390, 106), (437, 112))):
    line(f, S, (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), .14, .08)
    f.beam(S, (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])), .12, .5, -.17)
f.box(S, X(228), X(308), Y(155), Y(85), 0, .06)
f.box("brick:dark", X(240), X(296), Y(145), Y(100), .06, .08, (4,))
for a in (212, 310):
    f.box(S, X(a), X(a + 20), Y(140), Y(68), 0, .14)
# Shop.
win = s.box(X(158), .35, X(390), Y(680))
h.face(N, DEEP, head, [win])
door = s.box(X(158), .05, X(205), Y(680))
h.win(s.box(X(205), .6, X(390), Y(680)), N, 3, 1, -.18, None, D, False, "clear")
h.door(door, N, "wood", .35, -.25, True, D)
f.box(N, X(205), X(390), .35, .6, -.18, -.1)
for a, b in ((122, 153), (397, 437)):
    f.box(N, X(a), X(b), 0, Y(590), 0, .08)
    f.box(N, X(a) - .04, X(b) + .04, Y(590), Y(565), 0, .14)
f.cornice(N, 0, W, Y(567), Y(548), .16, ends=False)
f.box(D, X(152), X(396), Y(632), Y(575), .02, .06)
h.awning(N, X(140), min(X(450), W), Y(636), Y(668), .8, .2)
f.box("lamp", X(130), X(146), Y(718), Y(697), .08, .11)
f.box(D, X(122), X(148), Y(632), Y(592), .08, .14)
f.box("wood", X(210), X(300), .45, .52, .02, .15)
h.cafe(X(245), -.9)
h.cafe(X(345), -.9)
h.counter(X(180), X(385), d=-2.3)
h.goods(X(180), X(385), (1.5, 2.0), ("wood", S, "lamp"), 6)
h.lights(X(170), X(385), head - .3, -.8, 4)
h.chimneys(B, H)
h.save()
