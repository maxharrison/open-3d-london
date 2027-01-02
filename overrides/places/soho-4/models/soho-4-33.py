from block import *

B, D = "brick", "brick:dark"
h = Block("33", BASE | {B: (0x66493a, 0, .9), D: (0x52382c, 0, .9), "stucco": (0xe2e2de, 0, .8), "stone": (0xbfbcb2, 0, .8),
                        "wood": (0x5a4030, 0, .7), "in": (0xb89a74, 0, .8), "lamp": (0xffc878, 0, .4), "orange": (0xc8641e, 0, .6),
                        "green": (0x1f8a4a, 0, .6)}, [(140, 465, 732, 100)], 12.1)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(566)
h.body(B, head, inner="in", floor="wood")


def seg(a, b, y0, y1):
    x0, x1, t = X(a), X(b), np.linspace(0, np.pi, 5)
    return s.Polygon([(x0, Y(y0)), (x1, Y(y0)), *zip((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), Y(y1) - .14 + .14 * np.sin(t))])


wins = [seg(a, b, lo, hi) for a, b, lo, hi in ((188, 242, 555, 441), (296, 350, 558, 444), (192, 245, 388, 290), (300, 355, 388, 291),
                                              (192, 246, 235, 162), (302, 357, 235, 161))]
blind = [h.rect(a, b, y0, y1) for a, b, y0, y1 in ((405, 437, 446, 552), (408, 442, 291, 388), (410, 445, 160, 231))]
h.face(B, head, H, wins + blind)
h.glaze(wins, B, 2, 2, wood="sash")
for w in wins:
    f.surround("sash", w, .06, -.02, .02, False)
for w in blind:
    f.relief(D, w, -.1, -.1, "none")
    f.reveal(B, w, -.1, 0)
    f.surround("stucco", w, .07, -.02, .02, True)
f.box("stone", 0, W, H, H + .08, -.35, .05)
f.box("sash", X(360), X(400), Y(503), Y(480), 0, .04)
f.box("orange", X(374), X(420), Y(565), Y(533), .02, .14)
f.box("iron", X(372), X(422), Y(533), Y(529), 0, .15)
# The white shop front with two doors.
d1 = s.box(X(152), .04, X(192), Y(628))
l1 = s.box(X(152), Y(622), X(192), Y(603))
sw = s.box(X(203), Y(687), X(348), Y(603))
d2 = s.box(X(380), .12, X(432), Y(622))
h.face("stucco", DEEP, head, [d1, l1, sw, d2])
h.door(d1, "stucco", "stucco", glazed=True, frame="sash")
h.win(l1, "stucco", 1, 1, -.15, None, "sash", False)
f.box("green", X(158), X(185), Y(618), Y(607), -.15, -.12)
h.shopwin(sw, "stucco", 3, "sash")
h.door(d2, "stucco", "stucco", frame="sash")
f.box("stucco", 0, W, Y(601), Y(578), 0, .06)
f.cornice("stucco", 0, W, Y(576), head, .14, ends=False)
House.sign(h, "AVESTAN", X(260), X(400), Y(590) - .11, Y(590) + .11, .065, "iron", .12)
for a, b in ((140, 150), (194, 201), (358, 372), (445, 463)):
    f.box("stucco", X(a), X(b), 0, Y(601), 0, .05)
    f.box("stucco", X(a) - .03, X(b) + .03, 0, .22, 0, .08)
    f.box("stucco", X(a) - .02, X(b) + .02, Y(612), Y(601), 0, .09)
for a, b in ((205, 270), (276, 346)):
    p = s.box(X(a), .2, X(b), Y(695))
    f.relief("stucco", p.difference(p.buffer(-.04, join_style="mitre")), 0, .03)
f.box("sash", X(203), X(348), Y(691), Y(687), -.05, .08)
f.box("iron", X(361), X(371), Y(676), Y(648), .05, .08)
h.cafe(2.5, -1.0)
h.goods(1.2, 3.8, (1.6,), ("orange", "sash", "wood"), 5)
h.lights(1.0, 4.0, head - .5, -1.0, 4)
h.save()
