from block import *

B, D, BL = "brick", "brick:dark", "stucco:blue"
h = Block("27", BASE | {B: (0x85493a, 0, .9), D: (0x5a3228, 0, .9), BL: (0x18255a, 0, .6), "stone": (0xd2d2cd, 0, .8),
                        "wood": (0x142019, 0, .5), "in": (0x8c4a30, 0, .8), "lamp": (0xffb860, 0, .4)}, [(143, 680, 930, 62)], 16.2)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(692)
h.body(B, head, inner="in", floor="wood")
mid = [(268, 336), (369, 442), (473, 551)]
rows = [(140, 222), (282, 378), (440, 560), (594, 686)]
big = [w for y0, y1 in rows for w in h.wins([(262, 332), (367, 439), (470, 548)] if y0 == 594 else mid, y0, y1)]
side = [h.rect(a, b, y0, y1) for a, b, y0, y1 in ((194, 218, 145, 220), (192, 216, 285, 376), (190, 214, 438, 530), (190, 213, 594, 686),
                                                 (606, 635, 95, 174), (604, 633, 244, 342), (602, 630, 410, 512), (600, 627, 580, 678))]
h.face(B, head, H, big + side)
h.glaze(big, B, 4, 3, sill=None)
h.glaze(side, B, 2, 3, sill=None)
for w in big:
    f.box(D, w.bounds[0], w.bounds[2], w.bounds[3], w.bounds[3] + .17, 0, .03, (0, 1, 3, 4, 5))
for x0, _, x1, _ in [w.bounds for w in big[:3]]:
    f.box("stone", x0, x1, Y(694), Y(686), 0, .06, (0, 1, 3, 4, 5))
for a, b in ((240, 262), (341, 364), (445, 468), (556, 580)):
    f.box(B, X(a), X(b), Y(686), Y(105), 0, .09)
for y0 in (232, 390):
    for a in (300, 405, 512):
        for k in (-12, 12):
            f.box(D, X(a + k) - .04, X(a + k) + .04, Y(y0 + 34), Y(y0), 0, .02, (0, 1, 3, 4, 5))
f.box("stone", X(227), X(598), Y(105), H + .6, -.35, .05)
f.box(B, X(143), X(227), H, H + .1, -.4, .02)
f.box(B, X(598), X(680), H, H + .1, -.4, .02)
# The balcony.
f.box("iron", X(232), X(577), Y(548), Y(538), 0, .15)
f.railing("iron", X(232), X(577), Y(538), Y(470), .13, .42)
f.box("iron", X(232), X(577), Y(474), Y(468), .09, .15)
for a in (250, 345, 455, 560):
    f.box("iron", X(a) - .05, X(a) + .05, Y(562), Y(548), 0, .13)
f.box("stone", 0, W, Y(706), Y(687), 0, .09)
f.box("iron", X(146), X(146) + .1, Y(680), H - .6, 0, .1)
# Ground floor: the dark green door and the blue restaurant front.
fd = s.box(X(166), .04, X(226), Y(808))
light = s.box(X(172), Y(800), X(222), Y(760))
sd = s.box(X(250), .04, X(294), Y(764))
sw = s.box(X(306), Y(878), X(655), Y(764))
h.face("wood", DEEP, head, [fd, light, sd], s0=0, s1=X(240))
h.face(BL, DEEP, head, [sw, sd], s0=X(240), s1=W)
h.door(fd, "wood", "wood", frame="wood")
h.win(light, "wood", 4, 2, -.1, None, "wood", False)
h.door(sd, BL, BL, .35, glazed=True, frame=BL)
h.shopwin(sw, BL, 5, BL)
for a, b in ((370, 437), (577, 654)):
    p = s.box(X(a), Y(884), X(b), Y(762))
    f.relief("sash", p.difference(p.buffer(-.09, join_style="mitre")), -.16, .03)
f.box(BL, X(240), W, Y(712), Y(702), 0, .12)
f.box(BL, X(306), X(655), Y(895), Y(882), 0, .06)
for a in (234, 668):
    f.box("iron", X(a) - .13, X(a) + .13, Y(872), Y(830), 0, .06)
    f.box("lamp", X(a) - .09, X(a) + .09, Y(868), Y(834), .06, .07)
f.box("lamp", X(207), X(232), Y(792), Y(766), 0, .13)
for c in (7.0,):
    h.cafe(c, -.9)
h.lights(2.4, W - .4, 2.1, -1.1, 4)
h.save()
