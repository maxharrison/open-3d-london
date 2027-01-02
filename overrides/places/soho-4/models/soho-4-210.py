from lib_h9 import *

B, R, P, W2, Q = "brick", "brick:red", "stucco", "stucco:white", "stucco:red"
h = Block("210", mats({B: (0x66493c, 0, .9), R: (0x8a5040, 0, .9), P: (0xb9ad90, 0, .85), W2: (0xe6e4de, 0, .7),
                       Q: (0x9c2a2c, 0, .6), "sash:blue": (0x34366a, 0, .6), "wood": (0x8fb0ac, 0, .7)}), [(170, 490, 850, 125)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.keep = ()
head = Y(722)
h.body(B, head, inner=IN, floor="stone")
c, r = X(323.5), (X(412) - X(235)) / 2
arch = f.opening(c, r, Y(274), Y(178), True, 14)
w2, w1 = h.rect(237, 413, 323, 440), h.rect(242, 418, 490, 611)
shop, door = h.rect(194, 410, 736, 850), h.rect(420, 470, 690, 850)
h.face(B, Y(622), H, [arch, w2, w1])
h.win(arch, B, 1, 1, -.15, None, "sash", False)
x0, y0, x1, y1 = arch.bounds
for a in (281, 318, 369):
    f.box("sash", X(a) - .025, X(a) + .025, y0, Y(190), -.15, -.1, (4,))
f.box("sash", x0, x1, Y(222), Y(216), -.15, -.1, (4,))
f.relief(R, arch.buffer(.28).difference(arch).intersection(s.box(0, Y(265), W, 99)), 0, .04)
f.box(P, c - .12, c + .12, Y(176), Y(140), 0, .1)
for w in (w2, w1):
    h.win(w, B, 1, 1, -.15, "stone", "sash", False)
    x0, y0, x1, y1 = w.bounds
    q = (x1 - x0) / 4
    for x in (x0 + q, x1 - q):
        f.box("sash", x - .035, x + .035, y0, y1, -.15, -.09, (4,))
    for a, b in ((x0, x0 + q), (x1 - q, x1)):
        for y in (y0 + (y1 - y0) * .4, y0 + (y1 - y0) * .68):
            f.box("sash", a, b, y - .025, y + .025, -.15, -.11, (4,))
    t = np.linspace(0, np.pi, 11)
    head_arc = s.LineString([((x0 + x1) / 2 + q * .93 * np.cos(a), y1 - q - .06 + q * np.sin(a)) for a in t])
    f.relief("sash", head_arc.buffer(.035, cap_style="flat"), -.12, -.12, "none")
for py0, py1 in ((282, 322), (448, 488)):
    f.box(P, X(236), X(416), Y(py1), Y(py0), 0, .04)
    cy = (Y(py0) + Y(py1)) / 2
    f.relief(B, s.Polygon([(c - .35, cy), (c, cy + .17), (c + .35, cy), (c, cy - .17)]), .045, .06)
for a, b in ((170, 233), (414, 490)):
    f.box(P, X(a), X(b), Y(270), Y(256), 0, .04, (4,))
f.relief(P, s.Polygon([(X(262), H), (X(385), H), (X(385), Y(115)), (X(362), Y(100)), (X(352), Y(80)), (X(320), Y(72)), (X(290), Y(82)), (X(284), Y(108)), (X(262), Y(115))]), -.2, .04)
h.parapet(B, H, P)
f.railing("iron", X(180), X(262), H, H + .5, -.2, .35)
f.railing("iron", X(385), X(482), H, H + .5, -.2, .35)
h.face(P, DEEP, Y(622), [shop, door])
f.cornice("stone", 0, W, Y(650), Y(620), .14, ends=False)
for a in (170, 478):
    f.box("stone", X(a), min(X(a + 12), W), Y(650), Y(610), 0, .13)
board(h, None, 190, 352, 657, 710, W2, d=.07)
h.sign("SOHO FOOD & WINE", X(193), X(349), Y(697), Y(672), .07, "sash:blue")
board(h, None, 353, 409, 657, 708, Q, d=.075)
h.sign("POST", X(357), X(405), Y(682), Y(665), .075, W2)
h.sign("OFFICE", X(356), X(406), Y(702), Y(685), .075, W2)
f.box(D, X(190), X(350), Y(734), Y(714), -.05, .09)
h.shopwin(shop, P, 4, D)
h.door(door, P, "wood", .6, -.25, False, D)
f.lathe(Q, X(488), .06, [(.04, Y(690)), (.2, Y(675)), (.2, Y(650)), (.04, Y(640))], 8)
h.goods(.5, X(405), (.7, 1.2, 1.7), (Q, W2, "sash:blue", "wood"), 10, -1.2)
h.goods(.5, X(405), (1.0,), (W2, Q, D), 7)
h.lights(.5, X(405), 2.4, -.8, 3)
h.chimneys(B, H)
h.save()
