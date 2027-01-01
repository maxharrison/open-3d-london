from mine_h7 import *
h = start("147", {"brick": (0x8a3f2e, 0, .9), "red": (0xa8201f, 0, .55), "dred": (0x701c1c, 0, .6), "pier": (0x77665c, 0, .8)}, (140, 306, 793, 408), 14.1)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
B = "brick"
head = Y(672)
h.shell(B, head, H, floor="wood")
ups, tops = [], []
for a, b in ((178, 207), (247, 277)):
    r = (b - a) / 2
    t = s.Polygon([(X(a), Y(503)), (X(b), Y(503)), (X(b), Y(461)), (X(b - r / 2), Y(455)), (X(a + r), Y(453)), (X(a + r / 2), Y(455)), (X(a), Y(461))])
    tops.append(t)
ups = tops + h.wins([(175, 205), (244, 274)], 540, 590) + h.wins([(172, 202), (240, 270)], 627, 677 - 6)
h.face(B, head, H, ups)
for w in ups:
    sash(h, [w], B, 1, 2, "sash", "stone")
for w in tops:
    f.relief("stone", w.buffer(.14, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, Y(470), W, 99)), 0, .04)
for w in ups[2:]:
    x = (w.bounds[0] + w.bounds[2]) / 2
    h.lintel("orange" if False else "dred", w, .22, .02, .06)
    f.box("stone", x - .09, x + .09, w.bounds[3], w.bounds[3] + .32, 0, .06, (4,))
h.band("stone", 508, .34, .05)
h.band("stone", 607, .12, .08)
f.cornice("stone", 0, W, Y(443), Y(434), .1, ends=False)
f.cornice(B, 0, W, H - .25, H, .14, ends=False)
h.parapet(B, H, "dred")
f.box("iron", X(288), X(292), head, Y(440), 0, .1)
win = s.box(X(150), .6, X(254), Y(712))
door = s.box(X(260), .02, X(290), Y(712))
h.face("red", DEEP, head, [win, door])
h.shopwin(win, "red", 7, "red", 4)
h.door(door, "red", "red", .45, frame="dred")
board(h, "red", .02, W - .02, Y(698), Y(675), None, d=.09)
f.cornice("dred", 0, W, Y(675), Y(667), .15, ends=False)
h.awning("sash", X(147), X(295), Y(700), Y(704), .35, .18, "red", 18)
for x in (.14, W - .14):
    f.box("pier", x - .13, x + .13, 0, Y(695), 0, .09, (0, 4))
    f.box("red", x - .15, x + .15, Y(695), Y(675), 0, .14, (4,))
room(h, X(150), X(254), 8, (1.0, 1.5, 2.0), 0)
h.chimneys(B, H)
h.save()
