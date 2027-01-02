from lib_h9 import *

P, G, K, A = "stone:grey", "stucco:white", "stucco:black", "sash:gold"
h = Block("217", mats({P: (0xaaa596, 0, .85), G: (0xd6d4cd, 0, .75), K: (0x1d1f21, 0, .7), A: (0xb89438, .3, .4)}), [(165, 780, 1050, 100)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(825)
h.body(P, head, inner=IN, floor="wood")
rows = [h.wins([(225, 292), (312, 380), (402, 465), (535, 592), (626, 685), (720, 772)], 258, 338),
        h.wins([(220, 288), (308, 376), (398, 462), (530, 592), (624, 686), (718, 773)], 456, 555),
        h.wins([(217, 282), (305, 368), (395, 459), (528, 585), (620, 680), (715, 772)], 640, 749)]
flat = [w for r in rows for w in r]
h.face(P, Y(765), H, flat)
for w in flat:
    pane(f, w, 1, 2, "stucco:white", d=-.2)
for r in rows:
    for i in (0, 1, 3, 4):
        x0, y0, _, y1 = r[i].bounds[0], r[i].bounds[1], None, r[i].bounds[3]
        a, b = r[i].bounds[2], r[i + 1].bounds[0]
        f.box(D, a - .02, b + .02, y0, y1 + .08, 0, .08)
for a, b in ((170, 212), (478, 528)):
    f.box(P, X(a), X(b), Y(758), Y(430), 0, .09)
    f.box("stone", X(a - 4), X(b + 4), Y(445), Y(425), 0, .13)
    f.box("stone", X(a - 4), X(b + 4), Y(758), Y(722), .09, .12)
    f.box(P, X(a), X(b), Y(420), Y(362), 0, .07)
    f.box(P, X(a), X(b), Y(338), Y(258), 0, .07)
    f.lathe("stone", X((a + b) / 2), .08, [(.24, Y(338)), (.26, Y(310)), (.06, Y(290))], 8, half=True)
for py, t, out in ((185, .3, .3), (137, .1, .14), (350, .24, .22), (440, .08, .1), (567, .12, .14), (760, .14, .16)):
    f.box("stone", 0, W, Y(py) - t / 2, Y(py) + t / 2, 0, out, (4,))
for c in (250, 343, 434, 567, 662, 756):
    r = .2
    f.relief("stone", s.Point(X(c), Y(598)).buffer(r, quad_segs=1 if c in (343, 662) else 3), .03, .05)
h.parapet(P, H)
f.box(P, X(710), W, H, H + .6, -.5, 0)
h.face(G, DEEP, Y(765), [s.box(X(192), 0, X(300), Y(825)), h.rect(338, 495, 850, 1018), h.rect(502, 682, 850, 1018), h.rect(718, 778, 850, 1050)])
h.sign("NOPI", X(466), X(566), Y(808), Y(782), .0, K)
for c in (432, 522, 612):
    f.box("iron", X(c) - .02, X(c) + .02, Y(770), Y(764), 0, .22)
    f.box("lamp", X(c) - .1, X(c) + .1, Y(776), Y(768), .14, .24)
for a, b in ((165, 190), (303, 336), (684, 714)):
    f.box(G, X(a), X(b), 0, Y(825), 0, .09)
    f.box("stone", X(a) - .04, X(b) + .04, Y(840), Y(825), 0, .13)
    f.box("stone", X(a) - .04, X(b) + .04, 0, .3, 0, .12)
door = s.box(X(196), 0, X(297), Y(828))
h.door(door, G, K, 1.0, -.25, True, K)
board(h, None, 207, 258, 842, 878, G, d=-.15)
h.awning(K, X(340), W - .02, Y(826), Y(938), 1.1, .14)
for a, b in ((338, 495), (502, 682)):
    h.shopwin(h.rect(a, b, 850, 1018), G, 1, K)
    f.box(G, X(a), X(b), 0, Y(1018), -.2, -.05)
h.shopwin(h.rect(718, 778, 850, 1050), G, 1, K)
for a in (385, 550):
    f.box(K, X(a), X(a + 125), .45, .55, .02, .14, (4,))
for c in (370, 455, 545, 640):
    h.cafe(X(c), -.9)
h.goods(X(340), W - .4, (1.4, 1.9), ("sash", "wood", A), 10)
h.lights(X(340), W - .4, 2.4, -1.0, 4)
h.save()
