from more_r3 import *

B, C, D = "brick", "stucco", "sash:black"
h = K("79", BASE | {B: (0x884a3a, 0, .9), C: (0xddd8c6, 0, .85), D: (0x17191a, 0, .5), "green": (0x1f5c48, 0, .7), "wood": (0x5c3d28, 0, .7),
                    "lamp": (0xffc878, 0, .4)}, [(155, 622, 850, 300)], 13.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(702), Y(657)
h.body(B, head, floor="wood")
h.prism("slate", h.slab(2.6, 8.6).intersection(h.plan.buffer(-.4)), H - .35, 14.5)
L, M = X(297), X(388)
# The left part: pale, with brick and white bands beside the windows.
left = [w for a, b in ((580, 645), (452, 515), (335, 387)) for w in h.wins([(187, 218), (246, 275)], a, b)]
h.face(C, top, H + .2, left, .06, 0, L)
h.glaze(left, C, 2, 2, "iron")
for a, b in ((577, 648), (449, 518), (332, 390)):
    y0, y1 = Y(b), Y(a)
    for x0, x1 in ((156, 183), (279, 296)):
        h.flat(B, [s.box(X(x0), y0, X(x1), y1)], .075)
        h.stripes(C, [(X(x0), X(x1))], [y0 + (y1 - y0) * k for k in (.2, .5, .8)], .17, .09)
for py in (518, 388):
    f.box("slate", 0, L, Y(py) - .05, Y(py) + .05, .06, .14, (4,))
f.gable(C, 0, L, H + .2, .28, -.4, .1, True)
# The middle and the right part.
mid = [h.rect(314, 345, a, b) for a, b in ((598, 653), (477, 538), (362, 413))]
up = h.wins([(440, 472), (510, 546)], 362, 412)
h.face(B, top, H, mid + up, 0, L, W)
h.glaze(mid, B, 2, 2)
h.glaze(up, B, 2, 2)
bay0, bay1 = X(424), X(583)
for ys, segs in (((590, 615, 640), ((298, 312), (347, 424), (583, 622))), ((468, 495, 522), ((298, 312), (347, 424), (583, 622))),
                 ((370, 390, 408), ((298, 312), (347, 438), (474, 508), (548, 622)))):
    h.stripes(C, [(X(a), X(b)) for a, b in segs], [Y(p) for p in ys], .2)
f.relief(C, s.box(L, Y(447), W, Y(417)), 0, .05)
for py, out in ((452, .14), (570, .1), (352, .14)):
    f.cornice("stone", L, W, Y(py) - .09, Y(py) + .09, out, ends=False)
f.cornice("stone", L, W, H - .1, H + .12, .2, ends=False)
for a, b in ((386, 394), (612, 622)):
    f.box(B, X(a), X(b), top, H, 0, .1, (0, 4))
h.bay(B, bay0, bay1, .75, .2, top, Y(446), [(Y(652), Y(586)), (Y(525), Y(459))], 4, 2, .1)
for a, b in ((578, 568), (540, 532)):
    h.bayslab("stone", bay0, bay1, .75, .2, Y(a), Y(b), .05)
h.bayslab("stone", bay0, bay1, .75, .2, Y(447), Y(440), .14)
f.gable("stone", X(440), X(566), Y(440), .62, -.05, .3, True)
f.gable(B, X(452), X(554), Y(440), .44, -.05, .32, True)
# The curved gable with its window, bands and points.
gw = h.rect(470, 525, 252, 302)
line_ = [(392, 300), (412, 289), (432, 262), (455, 228), (478, 192), (505, 172), (532, 192), (556, 228), (580, 262), (602, 289), (621, 300)]
gable = s.Polygon([(X(a), Y(b)) for a, b in line_])
h.f.relief(B, gable.difference(gw), -.4, 0)
f.relief(B, gable, -.41, -.4, "none")
back = s.Polygon([(X(a), Y(b)) for a, b in line_]).simplify(.3)
c = X(506)
f.gable("slate", X(400), X(614), H - .1, Y(176) - H, -5, -.38)
edge = gable.difference(gable.buffer(-.17, join_style="mitre")).intersection(s.box(0, H + .14, W, 99))
f.relief(C, edge, 0, .09)
for y in (267, 289):
    f.relief(C, gable.buffer(-.1).intersection(s.box(0, Y(y) - .11, W, Y(y) + .11)).difference(gw.buffer(.1)), .02, .02, "none")
h.win(gw, B, 3, 2)
f.gable("stone", X(464), X(531), Y(248), .5, 0, .12, True)
for p, y0, y1 in ((464, 213, 180), (545, 213, 180), (505, 176, 142), (393, 300, 275), (618, 300, 262)):
    f.lathe("stone", X(p), -.15, [(.13, Y(y0) - .1), (.16, Y((y0 + y1) / 2)), (.02, Y(y1))], 4)
h.chimneys(B, H)
# The black ground floor.
door, w1 = h.rect(208, 245, 722, 848), h.rect(306, 388, 735, 812)
w2, d2 = h.rect(402, 540, 712, 812), h.rect(556, 598, 712, 848)
h.face(D, DEEP, top, [door, w1, w2, d2])
h.door(door, D, "wood", .4, glazed=True, frame=D)
h.door(d2, D, "wood", .4, glazed=True, frame=D)
h.shopwin(w1, D, 2, "wood")
h.shopwin(w2, D, 5, "wood", 2)
f.box(D, 0, W, top - .05, top + .1, 0, .15, (4,))
f.box(D, X(168), L, head - .1, top, 0, .11, (4,))
h.sign("GREEK ST.", X(178), X(288), Y(676), Y(662), .11, C, .2)
h.sign("LIVE", X(178), X(288), Y(697), Y(683), .11, C, .2)
h.awning("green", X(302), X(390), Y(674), Y(722), 1.0, .2)
h.awning("green", X(396), W - .1, Y(668), Y(675), .35, .2)
for x in (1.6, 4.6, 7.2, 9.0):
    h.cafe(x, -.95)
h.counter(6.2, 9.2, "wood", D)
h.goods(5.8, 9.8, (1.5, 2.0), ("green", "lamp", "wood"), 8)
h.lights(.8, 10.4, 2.7, -1.1, 6)
h.save()
