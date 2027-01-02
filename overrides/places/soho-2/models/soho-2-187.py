from h9_h9 import *
C, K = "stone", "sash:black"
h, head = start("187", {C: (0xc6bcaa, 0, .85), "stone:light": (0xd6cfbf, 0, .85), K: (0x202224, .2, .4), "red": (0x8c3c30, 0, .6)},
                (165, 652, 1030, 330), C, 885, 15.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
xs = [(219, 260), (282, 327), (360, 407), (443, 491), (522, 567)]
ups = wins(h, xs, 465, 550) + wins(h, xs, 603, 688) + wins(h, xs, 745, 825)
h.face(C, Y(832), H, ups)
for w in ups:
    h.win(w, C, 2, 2, -.18, None, K, False)
    x0, h0, x1, h1 = w.bounds
    f.box("stone:light", x0 - .08, x1 + .08, h1, h1 + .12, 0, .04, (4,))
for a in (270, 345, 425, 505):
    f.box("stone:light", X(a - 10), X(a + 10), Y(828), Y(390), 0, .1, (4,))
    f.box("stone:light", X(a - 6), X(a + 6), Y(390), H + .5, -.05, .09, (4,))
for a, b in ((165, 188), (628, 652)):
    f.box("stone:light", X(a), X(b), Y(830), H, 0, .05, (4,))
h.band("stone:light", 420, .12, .07)
h.band("red", 338, .16, .1)
for a in (215, 370, 530):
    f.box("red", X(a), X(a + 38), Y(398), Y(372), 0, .02, (4,))
h.parapet(C, H)
f.cornice("stone:light", 0, W, Y(842), Y(826), .15, ends=False)
h.sign("THE WARDOUR", X(478), X(622), Y(873), Y(855), .02, K, .14)
door, win, way = R(h, 198, 250, 912, 1028), R(h, 297, 488, 912, 990), R(h, 502, 612, 912, 1030)
h.face(C, DEEP, Y(832), [R(h, 196, 612, 885, 912), door, win, way])
f.box(K, X(196), X(612), Y(912), Y(885), -.15, -.05)
for py in (892, 899, 906):
    f.box("iron", X(196), X(612), Y(py + 2), Y(py), -.05, -.03, (4,))
h.face(K, DEEP, Y(912), [door, win, way], -.06)
h.door(door, K, K, 0, -.3, True, K)
h.shopwin(win, K, 5, K)
h.door(way, K, "iron", 0, -.4, frame=K)
f.box(K, X(292), X(492), 0, Y(990), -.08, .03, (0, 4))
h.cafe(X(345), -1.3)
h.cafe(X(440), -1.3)
h.lights(X(200), X(495), head - .2)
h.counter(X(260), X(450), d=-2.4)
for a in (187, 270, 345, 520, 625):
    f.box(K, X(a), X(a + 14), Y(825), Y(812), .05, .14)
h.save()
